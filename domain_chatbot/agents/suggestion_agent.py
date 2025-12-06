from domain_chatbot.utils.ollama_client import query_llama_json

class DomainSuggestionAgent:
    def __init__(self):
        pass

    def handle(self, user_text):
        result = self._generate_suggestions(user_text)
        
        suggestions = result.get("suggestions", [])
        topic = result.get("topic", "your request")
        
        if not suggestions:
             return {
                "suggestions": [],
                "final_message": "I couldn't generate any domains. Please try again."
            }
            
        return {
            "suggestions": suggestions,  # Pass the full list of objects
            "final_message": f"Here are some ideas for '{topic}':"
        }

    def _generate_suggestions(self, user_text):
        """
        Single-step generation: Takes user text, returns domains + inline explanations.
        """
        system_prompt = """
        You are a Domain Naming Expert.
        The user is asking for suggestions.
        
        Task:
        1. Analyze their request.
        2. Brainstorm no less than 3 and no more than 5 creative, modern domain names.
        3. For EACH domain, write a tiny reason (5-10 words).
        
        Output format (JSON ONLY):
        {
            "topic": "identified topic",
            "suggestions": [
                {"domain": "PianoHub.com", "reason": "Classic and central."},
                {"domain": "Keys.io", "reason": "Modern and tech-focused."}
            ]
        }
        """
        
        data = query_llama_json(system_prompt, user_text)
        
        if data and "suggestions" in data:
            return data
            
        # Fallback if LLM returns data but no suggestions or fails
        return {
            "topic": "uncertain",
            "suggestions": []
        }
