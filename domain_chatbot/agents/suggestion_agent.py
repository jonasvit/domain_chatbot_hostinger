"""
Domain Suggestion Agent.

A simple LLM-based agent that generates creative domain name suggestions.
This agent does NOT use MCP tools - it's purely generative.
"""
from typing import Any, Dict, List

from domain_chatbot.utils.config import get_supported_tlds
from domain_chatbot.utils.ollama_client import query_llama_json


class DomainSuggestionAgent:
    """
    Agent for generating domain name suggestions.
    
    This is a pure LLM agent - it generates creative domain names
    based on user input without checking availability.
    
    Note: Availability checking is handled separately by the
    DomainAvailabilityAgent which uses MCP tools.
    """
    
    def __init__(self):
        self.supported_tlds = get_supported_tlds()
    
    def handle(self, user_text: str) -> Dict[str, Any]:
        """
        Generate domain name suggestions based on user input.
        
        Args:
            user_text: User's description of what they need a domain for
            
        Returns:
            Dict with 'suggestions' list and 'final_message'
        """
        result = self._generate_suggestions(user_text)
        
        suggestions = result.get("suggestions", [])
        topic = result.get("topic", "your request")
        
        if not suggestions:
            return {
                "suggestions": [],
                "final_message": "I couldn't generate any domain suggestions. Please try describing your project differently."
            }
        
        return {
            "suggestions": suggestions,
            "final_message": f"Here are some domain name ideas for '{topic}':"
        }
    
    def _generate_suggestions(self, user_text: str) -> Dict[str, Any]:
        """
        Generate domain suggestions using LLM.
        
        Args:
            user_text: User's input describing their needs
            
        Returns:
            Dict with 'topic' and 'suggestions' list
        """
        tlds_list = ", ".join(self.supported_tlds)
        
        system_prompt = f"""You are a Domain Naming Expert.

IMPORTANT RULES:
1. You can ONLY use these TLDs: {tlds_list}
2. Do NOT suggest domains with any other TLD (no .world, .live, .xyz, etc.)
3. Generate 3-5 creative, memorable domain name suggestions

Task:
1. Identify what the user needs a domain for
2. Brainstorm creative, modern domain names using ONLY the allowed TLDs
3. For each suggestion, provide a short reason (5-10 words)

Output format (JSON ONLY):
{{
    "topic": "identified topic or business type",
    "suggestions": [
        {{"domain": "CoolDomain.com", "reason": "Short, memorable reason."}},
        {{"domain": "AnotherIdea.io", "reason": "Why this works."}}
    ]
}}

Be creative with:
- Compound words (TechHub, FastStart)
- Action words (GetX, TryX, GoX)
- Modern suffixes (ify, ly, io style names)
- Industry-relevant terms"""
        
        data = query_llama_json(system_prompt, user_text)
        
        if data and "suggestions" in data:
            # Filter suggestions to only include valid TLDs
            filtered = self._filter_valid_suggestions(data["suggestions"])
            return {
                "topic": data.get("topic", "your request"),
                "suggestions": filtered
            }
        
        return {
            "topic": "your request",
            "suggestions": []
        }
    
    def _filter_valid_suggestions(self, suggestions: List[Dict]) -> List[Dict]:
        """
        Filter suggestions to only include supported TLDs.
        
        Sometimes the LLM ignores instructions and uses unsupported TLDs.
        This ensures we only return valid suggestions.
        
        Args:
            suggestions: List of suggestion dicts with 'domain' key
            
        Returns:
            Filtered list with only valid TLDs
        """
        valid = []
        for item in suggestions:
            domain = item.get("domain", "")
            if not domain or "." not in domain:
                continue
            
            tld = "." + domain.split(".")[-1].lower()
            if tld in self.supported_tlds:
                valid.append(item)
        
        return valid[:5]  # Cap at 5 suggestions
