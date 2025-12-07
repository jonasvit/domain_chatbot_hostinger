"""
Chat Router.

Routes user messages to the appropriate agent based on intent classification.
"""
from typing import Any, Dict

from domain_chatbot.agents import DomainAvailabilityAgent, DomainSuggestionAgent
from domain_chatbot.chat.intent_classifier import classify_intent
from domain_chatbot.utils.domain_utils import extract_domain_from_text


class ChatRouter:
    """
    Routes user messages to the appropriate agent.
    
    Supports two main intents:
    - AVAILABILITY: Check if a specific domain is available
    - SUGGESTION: Generate domain name ideas
    """
    
    def __init__(self):
        self.avail_agent = DomainAvailabilityAgent()
        self.suggest_agent = DomainSuggestionAgent()

    def handle_message(self, user_text: str) -> Dict[str, Any]:
        """
        Process user message and route to appropriate agent.
        
        Args:
            user_text: User's input message
            
        Returns:
            Dict with 'kind', 'final_message', and agent-specific data
        """
        intent = classify_intent(user_text)
        
        if intent == "SUGGESTION":
            response = self.suggest_agent.handle(user_text)
            return {
                "kind": "suggestions",
                "final_message": response["final_message"],
                "suggestions": response["suggestions"]
            }

        elif intent == "AVAILABILITY":
            domain = extract_domain_from_text(user_text)
            
            if domain:
                response = self.avail_agent.handle(domain)
                return {
                    "kind": "availability",
                    "final_message": response["final_message"],
                    "steps": response["steps"]
                }
            else:
                return {
                    "kind": "help", 
                    "final_message": (
                        "I understood you want to check a domain, but I couldn't find "
                        "a domain name (like 'example.com') in your message. "
                        "Could you please include the full domain?"
                    )
                }

        else:
            # Fallback for OTHER intent
            return {
                "kind": "help",
                "final_message": (
                    "I am sorry, I didn't catch that. I can help you with the following:\n\n"
                    "• **Check availability** - Ask 'Is example.com available?'\n\n"
                    "• **Get suggestions** - Ask 'Suggest domains for a tech blog'\n\n"
                    "What would you like to do?"
                )
            }
