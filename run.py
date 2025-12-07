"""
CLI interface for the Domain Chatbot.

Run with: python run.py
"""
from domain_chatbot.chat.router import ChatRouter


def format_step(step):
    """
    Format a tool step into human-readable output.
    
    Works with any MCP tool - no hardcoded tool names.
    """
    if not isinstance(step, dict):
        return [str(step)]
    
    tool = step.get("tool", "unknown")
    args = step.get("args") or {}
    result = step.get("result") or {}
    error = step.get("error")
    
    messages = []
    
    # Show tool call with arguments
    args_str = ", ".join(f"{k}={v}" for k, v in args.items())
    messages.append(f"  [Tool] {tool}({args_str})")
    
    # Show result or error
    if error:
        messages.append(f"  [Error] {error}")
    elif result:
        result_str = ", ".join(f"{k}={v}" for k, v in result.items())
        messages.append(f"  [Result] {result_str}")
    
    return messages


def main():
    router = ChatRouter()
    print("=" * 45)
    print("  Domain chatbot")
    print("=" * 45)
    print("Type 'quit' or 'exit' to exit.\n")
    
    while True:
        try:
            text = input("\nUser: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nTill the next time!")
            break
            
        if text.lower() in ["quit", "exit"]:
            print("Till the next time!")
            break
        if not text:
            continue
        
        print("\n(Thinking...)")
        try:
            resp = router.handle_message(text)
        except Exception as e:
            print(f"Error: {e}")
            continue
        
        # Show tool steps if present (works for any agent that uses MCP tools)
        steps = resp.get("steps", [])
        if steps:
            print("\n[Steps of agent thoughts]")
            for step in steps:
                for msg in format_step(step):
                    print(msg)
        
        # Show final message
        final_message = resp.get("final_message", "")
        if final_message:
            print(f"\nBot: {final_message}")
        
        # Show suggestions if present
        suggestions = resp.get("suggestions", [])
        if suggestions:
            for s in suggestions:
                if isinstance(s, dict):
                    domain = s.get('domain', 'Unknown')
                    reason = s.get('reason', '')
                    print(f"  - {domain} — {reason}")
                else:
                    print(f"  - {s}")


if __name__ == "__main__":
    main()
