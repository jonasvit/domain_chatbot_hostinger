import asyncio
import sys
import json
import threading
import platform
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Windows-specific: ensure ProactorEventLoop is used for subprocess support
if platform.system() == "Windows":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

class MCPClient:
    """
    A persistent client for the MCP Server.
    Runs the async loop in a background thread to allow synchronous calls.
    """
    def __init__(self):
        # On Windows, we need ProactorEventLoop for subprocess support
        if platform.system() == "Windows":
            self.loop = asyncio.ProactorEventLoop()
        else:
            self.loop = asyncio.new_event_loop()
        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.session = None
        self._connected = threading.Event()
        self._stop_event = None
        self._last_error = None

    def _run_loop(self):
        asyncio.set_event_loop(self.loop)
        try:
            self.loop.run_until_complete(self._lifecycle())
        finally:
            self.loop.close()

    async def _lifecycle(self):
        self._stop_event = asyncio.Event()
        
        server_params = StdioServerParameters(
            command=sys.executable, 
            args=["-m", "domain_chatbot.mcp.server"],
            env=None,  # Inherit environment
        )

        try:
            async with stdio_client(server_params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    self.session = session
                    self._connected.set()
                    
                    # Keep the session open until stopped
                    await self._stop_event.wait()
        except Exception as e:
            # Store the error for debugging
            self._last_error = str(e) if str(e) else repr(e)
            print(f"MCP Client Background Error: {self._last_error}", file=sys.stderr)
        finally:
            self.session = None
            self._connected.clear()

    def start(self):
        if not self.thread.is_alive():
            self.thread.start()
            # Wait for connection to be ready (with timeout)
            if not self._connected.wait(timeout=10):  # Increased timeout for Streamlit
                error_detail = self._last_error or "No error details available"
                raise RuntimeError(f"Timed out waiting for MCP Server connection. Details: {error_detail}")

    def call_tool(self, tool_name, arguments):
        if not self.session:
            raise RuntimeError("MCP Client is not connected")
            
        future = asyncio.run_coroutine_threadsafe(
            self.session.call_tool(tool_name, arguments=arguments), 
            self.loop
        )
        try:
            result = future.result(timeout=10)
        except Exception as e:
            raise RuntimeError(f"Tool execution failed: {e}")

        # Parse Result
        if result.content and hasattr(result.content[0], 'text'):
            text_output = result.content[0].text
            try:
                return json.loads(text_output)
            except json.JSONDecodeError:
                return text_output
        return None

# Singleton Instance
_client_instance = None
_client_lock = threading.Lock()

def get_client():
    global _client_instance
    with _client_lock:
        # Check if we need to create or recreate the client
        if _client_instance is None or not _client_instance._connected.is_set():
            # Reset to None in case it was a failed instance
            _client_instance = None
            
            client = MCPClient()
            try:
                client.start()
                _client_instance = client  # Only set after successful start
            except Exception as e:
                # Ensure we don't leave a broken client around
                raise RuntimeError(f"Failed to start MCP Client: {e}")
    return _client_instance

def call_mcp_tool(tool_name, **kwargs):
    """
    Synchronous wrapper that reuses the persistent MCP connection.
    """
    client = get_client()
    return client.call_tool(tool_name, kwargs)
