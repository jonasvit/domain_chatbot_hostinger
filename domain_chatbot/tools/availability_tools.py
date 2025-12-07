"""
Domain availability tools.

These are the actual implementations that the MCP server exposes as tools.
"""
from domain_chatbot.utils.config import get_supported_tlds, get_taken_domains


class InternalTLDCheckTool:
    """Check if a TLD is supported by the system."""
    
    def __init__(self):
        self.supported = set(get_supported_tlds())

    def run(self, tld: str) -> dict:
        """
        Check if TLD is supported.
        
        Args:
            tld: TLD to check (e.g., ".com")
            
        Returns:
            Dict with 'supported' boolean
        """
        tld = tld.lower().strip()
        return {"supported": tld in self.supported}


class GlobalAvailabilityCheckTool:
    """Check if a domain is available for registration."""
    
    def __init__(self):
        self.taken = set(d.lower() for d in get_taken_domains())

    def run(self, domain: str) -> dict:
        """
        Check if domain is available.
        
        Args:
            domain: Full domain name (e.g., "example.com")
            
        Returns:
            Dict with 'available' boolean
        """
        domain = domain.lower().strip()
        return {"available": domain not in self.taken}
