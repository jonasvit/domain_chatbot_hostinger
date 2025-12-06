import json
import logging
from mcp.server.fastmcp import FastMCP
from domain_chatbot.tools.availability_tools import InternalTLDCheckTool, GlobalAvailabilityCheckTool

# Suppress MCP debug logging
logging.getLogger("mcp").setLevel(logging.WARNING)

# Initialize the MCP Server
mcp = FastMCP("DomainChatbot")

# Instantiate your existing tool classes
tld_tool = InternalTLDCheckTool()
avail_tool = GlobalAvailabilityCheckTool()

@mcp.tool()
def check_tld(tld: str) -> str:
    """Checks if a TLD (e.g. .com) is supported. Returns JSON."""
    result = tld_tool.run(tld)
    return json.dumps(result)

@mcp.tool()
def check_availability(domain: str) -> str:
    """Checks if a domain name is available globally. Returns JSON."""
    result = avail_tool.run(domain)
    return json.dumps(result)

if __name__ == "__main__":
    # This starts the server on stdio (standard input/output)
    mcp.run()
