import asyncio
import sys
import json
import threading
import platform
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

if platform.system() == "Windows":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

class MCPClient:
    def __init__(self):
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
            env=None,
        )
        try:
            async with stdio_client(server_params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    self.session = session
                    self._connected.set()
                    await self._stop_event.wait()
        except Exception as e:
            self._last_error = str(e) if str(e) else repr(e)
            print(f"MCP Client Error: {self._last_error}", file=sys.stderr)
        finally:
            self.session = None
            self._connected.clear()

    def start(self):
        if not self.thread.is_alive():
            self.thread.start()
            if not self._connected.wait(timeout=10):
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

        if result.content and hasattr(result.content[0], 'text'):
            try:
                return json.loads(result.content[0].text)
            except json.JSONDecodeError:
                return result.content[0].text
        return None
    
    def list_tools(self):
        if not self.session:
            raise RuntimeError("MCP Client is not connected")
        future = asyncio.run_coroutine_threadsafe(self.session.list_tools(), self.loop)
        try:
            result = future.result(timeout=10)
        except Exception as e:
            raise RuntimeError(f"Failed to list tools: {e}")
        
        tools = []
        for tool in result.tools:
            tool_info = {"name": tool.name, "description": tool.description or "", "parameters": {}, "required": []}
            if hasattr(tool, 'inputSchema') and tool.inputSchema:
                schema = tool.inputSchema
                tool_info["required"] = schema.get("required", [])
                if "properties" in schema:
                    for param_name, param_info in schema["properties"].items():
                        tool_info["parameters"][param_name] = {"type": param_info.get("type", "string"), "description": param_info.get("description", "")}
            tools.append(tool_info)
        return tools

_client_instance = None
_client_lock = threading.Lock()

def get_client():
    global _client_instance
    with _client_lock:
        if _client_instance is None or not _client_instance._connected.is_set():
            _client_instance = None
            client = MCPClient()
            try:
                client.start()
                _client_instance = client
            except Exception as e:
                raise RuntimeError(f"Failed to start MCP Client: {e}")
    return _client_instance

def call_mcp_tool(tool_name, **kwargs):
    client = get_client()
    return client.call_tool(tool_name, kwargs)

def list_mcp_tools():
    client = get_client()
    return client.list_tools()
