from domain_chatbot.agents import DomainAvailabilityAgent, DomainSuggestionAgent
from domain_chatbot.chat.intent_classifier import classify_intent

class ChatRouter:
    def __init__(self):
        self.avail_agent = DomainAvailabilityAgent()
        self.suggest_agent = DomainSuggestionAgent()

    def handle_message(self, user_text):
        # 1. Use LLM to classify intent
        intent = classify_intent(user_text)
        
        if intent == "SUGGESTION":
            response = self.suggest_agent.handle(user_text)
            return {
                "kind": "suggestions",
                "final_message": response["final_message"],
                "suggestions": response["suggestions"]
            }

        elif intent == "AVAILABILITY":
            words = user_text.split()
            domain = next((w for w in words if "." in w), None)
            
            if domain:
                domain = domain.strip("?.!,")
                response = self.avail_agent.handle(domain)
                return {
                    "kind": "availability",
                    "final_message": response["final_message"],
                    "steps": response["steps"]
                }
            else:
                # Intent was availability but no domain found
                return {
                    "kind": "help", 
                    "final_message": "I understood you want to check a domain, but I couldn't find the name (like 'example.com') in your message. Could you double-check?"
                }

        else:
            # Fallback / OTHER - Nicer message
            return {
                "kind": "help",
                "final_message": (
                    "I'm sorry, I didn't quite catch that. My role is to help you with domain names.\n\n"
                    "I can **check availability** (e.g., *'Is tastypizza.com free?'*) "
                    "or **suggest new names** (e.g., *'Names for a tech blog'*).\n\n"
                    "Would you like to try one of those?"
                )
            }
