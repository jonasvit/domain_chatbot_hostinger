from domain_chatbot.chat.router import ChatRouter

def main():
    router = ChatRouter()
    print("=== Domain Chatbot (Llama Powered) ===")
    print("Type 'quit' to exit.\n")
    
    while True:
        try:
            text = input("\nUser: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
            
        if text.lower() in ["quit", "exit"]: break
        if not text: continue
        
        print("(Thinking...)")
        try:
            resp = router.handle_message(text)
        except Exception as e:
            print(f"Error: {e}")
            continue
        
        # 1. Availability Steps
        if resp.get("kind") == "availability":
            print("\n[Thinking Steps]:")
            for step in resp.get("steps", []):
                print(f" - {step}")
        
        # 2. Final Message
        print(f"Bot: {resp['final_message']}")
        
        # 3. Suggestions (Formatted)
        if resp.get("kind") == "suggestions":
            suggestions = resp.get("suggestions", [])
            if not suggestions:
                print(" (No suggestions found)")
            
            for s in suggestions:
                if isinstance(s, dict):
                    # Clean format:  - Domain.com (Reason)
                    domain = s.get('domain', 'Unknown')
                    reason = s.get('reason', '')
                    print(f" - **{domain}** ({reason})")
                else:
                    # Fallback for old string format
                    print(f" - {s}")

if __name__ == "__main__":
    main()
