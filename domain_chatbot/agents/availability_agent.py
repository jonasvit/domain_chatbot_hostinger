from domain_chatbot.mcp.client import call_mcp_tool

class DomainAvailabilityAgent:
    def __init__(self):
        pass # No local tools needed!

    def handle(self, domain):
        steps = []
        steps.append(f"Checking domain: {domain}")

        if "." not in domain:
            return {"steps": steps, "final_message": "Error: Domain must have a TLD (like .com)"}
        
        tld = "." + domain.split(".")[-1]
        
        # Call MCP Server via Client
        tld_result = call_mcp_tool("check_tld", tld=tld)
        
        is_supported = tld_result.get("supported", False)
        steps.append(f"TLD {tld} supported: {is_supported}")
        
        if not is_supported:
            return {"steps": steps, "final_message": f"Sorry, the TLD {tld} is not supported by our system."}

        steps.append("Checking global availability...")
        
        # Call MCP Server via Client
        avail_result = call_mcp_tool("check_availability", domain=domain)
        is_available = avail_result.get("available", False)
        
        final_msg = f"The domain {domain} is available." if is_available else f"The domain {domain} is already taken."
        
        return {"steps": steps, "final_message": final_msg}
