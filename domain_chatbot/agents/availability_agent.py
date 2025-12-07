"""
Domain Availability Agent.

An MCP-powered agent that checks domain availability.
The agent discovers available tools and reasons about which to use.
"""
from typing import Any, Dict

from domain_chatbot.agents.base import Agent
from domain_chatbot.utils.domain_utils import is_valid_domain


# Simple, task-focused instructions
# Does NOT tell the agent which specific tools to use - it figures that out
# from reading the tool descriptions provided by the MCP server
INSTRUCTIONS = """You are a domain availability assistant.

Your job is to help users find out if a domain name can be registered.

When checking a domain:
- First verify we support the domain's extension (TLD like .com, .io, etc.)
- If the extension is not supported, tell the user immediately
- If the extension is supported, check if the domain is available
- Give a clear, helpful answer about whether they can register the domain

Be concise but informative in your responses."""


class DomainAvailabilityAgent:
    """
    Agent for checking domain availability.
    
    This agent uses MCP tools to check domains. It reads tool descriptions
    to understand what tools are available and decides which to use based
    on the user's request.
    """
    
    def __init__(self, model: str = None):
        """
        Initialize the availability agent.
        
        Args:
            model: Ollama model to use (default: llama3)
        """
        self._agent = Agent(
            name="DomainAvailabilityAgent",
            instructions=INSTRUCTIONS,
            model=model,
        )
    
    def handle(self, domain: str) -> Dict[str, Any]:
        """
        Check if a domain is available.
        
        Args:
            domain: The domain to check (e.g., "example.com")
            
        Returns:
            Dict with 'steps' list and 'final_message' string
        """
        # Validate domain format before calling agent
        if not is_valid_domain(domain):
            return {
                "steps": [],
                "final_message": "Please provide a valid domain with a TLD (e.g., example.com)"
            }
        
        task = f"Check if the domain '{domain}' is available for registration."
        result = self._agent.run(task)
        
        return {
            "steps": result.get("steps", []),
            "final_message": result.get("final_message", "Could not determine availability.")
        }
