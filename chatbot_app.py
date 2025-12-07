"""
Streamlit interface for the Domain Chatbot.

Run with: streamlit run chatbot_app.py
"""
import streamlit as st
from domain_chatbot.chat.router import ChatRouter

# Page Setup
st.set_page_config(page_title="Domain chatbot")
st.title("Domain chatbot")

# Initialize Session State
if "messages" not in st.session_state:
    st.session_state.messages = []
if "router" not in st.session_state:
    st.session_state.router = ChatRouter()


def format_steps_as_conversation(steps):
    """
    Format tool steps as friendly conversation messages.
    
    Returns a list of message strings to display.
    """
    messages = []
    
    for step in steps:
        if not isinstance(step, dict):
            messages.append(str(step))
            continue
        
        tool = step.get("tool", "")
        args = step.get("args") or {}
        result = step.get("result") or {}
        error = step.get("error")
        
        # Handle known tools with friendly messages
        if tool == "check_tld":
            tld = args.get("tld", "")
            messages.append("Checking supported TLD...")
            if error:
                messages.append(f"Error checking TLD: {error}")
            elif result.get("supported"):
                messages.append(f"Yes, {tld} is supported.")
            else:
                messages.append(f"Sorry, {tld} is not supported.")
        
        elif tool == "check_availability":
            domain = args.get("domain", "")
            messages.append("Checking global availability...")
            if error:
                messages.append(f"Error checking availability: {error}")
            elif result.get("available"):
                messages.append(f"The domain {domain} is available!")
            else:
                messages.append(f"The domain {domain} is taken.")
        
        else:
            # Generic fallback for unknown tools
            messages.append(f"Running {tool}...")
            if error:
                messages.append(f"Error: {error}")
            elif result:
                result_str = ", ".join(f"{k}={v}" for k, v in result.items())
                messages.append(f"Result: {result_str}")
    
    return messages


def display_msg(msg, is_active=False):
    """
    Renders a single message (User or Assistant) to the UI.
    """
    role = msg["role"]
    content = msg["content"]
    
    with st.chat_message(role):
        if role == "user":
            st.write(content)
        else:
            # Show steps as conversation if present
            steps = content.get("steps", [])
            if steps:
                step_messages = format_steps_as_conversation(steps)
                if is_active:
                    with st.status("Thinking...", expanded=True) as status:
                        for msg_text in step_messages:
                            st.write(f"Bot: {msg_text}")
                        status.update(label="Done", state="complete", expanded=False)
                else:
                    with st.expander("Show thinking process", expanded=False):
                        for msg_text in step_messages:
                            st.write(f"Bot: {msg_text}")
            
            # Show final message
            final_message = content.get("final_message", "")
            if final_message:
                st.write(final_message)
            
            # Show suggestions if present
            suggestions = content.get("suggestions", [])
            if suggestions:
                for item in suggestions:
                    if isinstance(item, dict):
                        domain_name = item.get("domain", "Unknown")
                        reason = item.get("reason", "")
                        st.markdown(f"- **{domain_name}** — _{reason}_")
                    elif isinstance(item, str):
                        st.markdown(f"- `{item}`")


# Main Chat Loop
# Render history first
for msg in st.session_state.messages:
    display_msg(msg, is_active=False)

# Input Handling
if prompt := st.chat_input("Ask me about domains..."):
    # 1. Show User Message
    user_msg = {"role": "user", "content": prompt}
    st.session_state.messages.append(user_msg)
    display_msg(user_msg, is_active=True)

    # 2. Generate Response
    with st.spinner("Thinking..."):
        try:
            response = st.session_state.router.handle_message(prompt)
        except Exception as e:
            response = {"kind": "error", "final_message": f"An error occurred: {str(e)}"}
    
    # 3. Show Bot Message
    bot_msg = {"role": "assistant", "content": response}
    st.session_state.messages.append(bot_msg)
    display_msg(bot_msg, is_active=True)
