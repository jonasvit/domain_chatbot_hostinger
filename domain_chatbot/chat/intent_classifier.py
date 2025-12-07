"""
Intent Classification.

Uses LLM to classify user intent into actionable categories.
"""
from domain_chatbot.utils.ollama_client import query_llama_json


SYSTEM_PROMPT = """You are an Intent Classifier. Classify the user's message into EXACTLY ONE category.

Respond with JSON: {"intent": "AVAILABILITY" | "SUGGESTION" | "OTHER"}

=== CLASSIFICATION CRITERIA ===

AVAILABILITY: The user is explicitly REQUESTING to check whether a specific domain 
name can be purchased/registered. They want a yes/no answer about domain availability.
- Must contain an explicit request to CHECK or VERIFY availability
- Example: "Is example.com available?", "Can I buy test.io?", "Check if shop.net is taken"

SUGGESTION: The user is explicitly REQUESTING you to GENERATE or CREATE new domain 
name ideas for them. They want you to come up with names they haven't thought of.
- Must contain an explicit request for YOU to produce/generate names
- Example: "Suggest domains for my bakery", "I need name ideas for a tech startup"

OTHER: EVERYTHING ELSE. This includes:
- Greetings, small talk, off-topic questions
- Opinion questions ("Do you think X is good?", "Would Y work?")
- Hypothetical scenarios ("What if...", "Would people...")
- Questions ABOUT a domain (not requesting availability check)
- Any message where the user is NOT making an actionable request

=== KEY PRINCIPLE ===
Ask yourself: "Is the user making a DIRECT REQUEST for me to perform an action?"
- If they want me to CHECK availability → AVAILABILITY
- If they want me to GENERATE names → SUGGESTION  
- If neither (opinions, questions, chat, hypotheticals) → OTHER

When in doubt, choose OTHER."""


def classify_intent(user_text: str) -> str:
    """
    Classify user intent using LLM.
    
    Args:
        user_text: User's input message
        
    Returns:
        Intent string: "AVAILABILITY", "SUGGESTION", or "OTHER"
    """
    data = query_llama_json(SYSTEM_PROMPT, user_text)
    
    if data and "intent" in data:
        intent = data["intent"].upper()
        if intent in ("AVAILABILITY", "SUGGESTION", "OTHER"):
            return intent
    
    return "OTHER"
