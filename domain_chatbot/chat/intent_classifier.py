from domain_chatbot.utils.ollama_client import query_llama_json

def classify_intent(user_text):
    """
    Classifies intent using a Hybrid approach (Rules + LLM).
    """
    user_upper = user_text.upper()
    
    # --- 1. Pre-Check: Fast & Reliable Rules ---
    suggestion_triggers = [
        "SUGGEST", "GIVE ME", "NEED NAMES", "IDEAS FOR", 
        "BRAINSTORM", "HELP ME FIND", "LIST OF", "SOME NAMES"
    ]
    if any(trigger in user_upper for trigger in suggestion_triggers):
        return "SUGGESTION"
        
    if ("CHECK" in user_upper or "IS" in user_upper or "AVAILABLE" in user_upper) and "." in user_text:
        return "AVAILABILITY"

    # --- 2. LLM Check (For nuanced/ambiguous cases) ---
    system_prompt = """
    You are the Intent Classifier for a specialized Domain Name Chatbot.
    Your ONLY purpose is to handle two specific tasks:
    1. Checking if a domain is available (AVAILABILITY).
    2. Suggesting new domain names (SUGGESTION).

    Any request that does not strictly fit these two tasks is OFF-TOPIC (OTHER).

    Classify the user's input into exactly one JSON category:
    {"intent": "AVAILABILITY" | "SUGGESTION" | "OTHER"}
    
    STRICT RULES:
    - "is google.com free?" -> AVAILABILITY
    - "I need a name for a pizza shop" -> SUGGESTION
    - "hello", "hi", "how are you?" -> OTHER
    - "who are you?", "what is your name?" -> OTHER
    - "write me code", "tell me a joke" -> OTHER
    - "what is the capital of France?" -> OTHER
    
    If you are unsure, choose OTHER.
    """
    
    data = query_llama_json(system_prompt, user_text)
    
    if data and "intent" in data: 
        intent = data["intent"].upper()
        
        # --- 3. Post-Check: Safety Net ---
        if intent == "OTHER":
            # Only force suggestion if the user explicitly mentions domain context
            domain_context = ("DOMAIN" in user_upper) or ("WEBSITE" in user_upper)
            wants_ideas = ("NAME" in user_upper) or ("IDEA" in user_upper) or ("SUGGEST" in user_upper)
            if domain_context and wants_ideas:
                return "SUGGESTION"
            return "OTHER"
        return intent
        
    return "OTHER"
