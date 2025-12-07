"""
MCP Server for Domain Chatbot.

Exposes domain-related tools via the Model Context Protocol.
Tools are discoverable by agents which use their descriptions
to understand when and how to use them.
"""
import json
import logging
from mcp.server.fastmcp import FastMCP
from domain_chatbot.tools.availability_tools import InternalTLDCheckTool, GlobalAvailabilityCheckTool

logging.getLogger("mcp").setLevel(logging.WARNING)

mcp = FastMCP("DomainChatbot")

# Initialize tool implementations
tld_tool = InternalTLDCheckTool()
avail_tool = GlobalAvailabilityCheckTool()


@mcp.tool()
def check_tld(tld: str) -> str:
    """
    Check if a top-level domain (TLD) is supported by our registration system.
    
    Use this tool FIRST before checking domain availability to verify we support
    the TLD. For example, we support .com, .io, .net but may not support .xyz.
    
    Args:
        tld: The TLD to check, including the dot (e.g., ".com", ".io", ".net").
             Must start with a dot.
    
    Returns:
        JSON with "supported": true/false indicating if registrations are available
        for this TLD.
    
    Example:
        Input: tld=".com"
        Output: {"supported": true}
        
        Input: tld=".xyz" 
        Output: {"supported": false}
    """
    result = tld_tool.run(tld)
    return json.dumps(result)


@mcp.tool()
def check_availability(domain: str) -> str:
    """
    Check if a specific domain name is available for registration.
    
    Use this tool to determine if a full domain (like "example.com") can be
    purchased. Only use this AFTER confirming the TLD is supported.
    
    Args:
        domain: The full domain name to check (e.g., "example.com", "mysite.io").
                Should be lowercase and include the TLD.
    
    Returns:
        JSON with "available": true/false indicating if the domain can be registered.
        - available=true: Domain is free and can be purchased
        - available=false: Domain is already taken by someone else
    
    Example:
        Input: domain="cooldomain.com"
        Output: {"available": true}
        
        Input: domain="google.com"
        Output: {"available": false}
    """
    result = avail_tool.run(domain)
    return json.dumps(result)


if __name__ == "__main__":
    mcp.run()
