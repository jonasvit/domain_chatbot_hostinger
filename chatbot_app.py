import streamlit as st
from domain_chatbot.chat.router import ChatRouter

# Page Setup
st.set_page_config(page_title="Domain Chatbot (Llama Powered)", page_icon="🤖")
st.title("🤖 Domain Chatbot")

# Initialize Session State
if "messages" not in st.session_state:
    st.session_state.messages = []
if "router" not in st.session_state:
    st.session_state.router = ChatRouter()

def display_msg(msg, is_active=False):
    """
    Renders a single message (User or Assistant) to the UI.
    """
    role = msg["role"]
    content = msg["content"]
    
    # Force a container to ensure isolation
    with st.chat_message(role):
        if role == "user":
            st.write(content)
        else:
            # Handle Assistant Responses
            
            # 1. Show Availability Steps (if applicable)
            if content.get("kind") == "availability":
                steps = content.get("steps", [])
                if steps:
                    if is_active:
                        with st.status("Checking...", expanded=True) as status:
                            for step in steps:
                                st.write(step)
                            status.update(label="Check Complete", state="complete", expanded=False)
                    else:
                        with st.expander("Availability Check Details", expanded=False):
                            for step in steps:
                                st.write(step)
            
            # 2. Show Final Message (The main text)
            if "final_message" in content:
                st.write(content["final_message"])
            
            # 3. Show Suggestions
            if content.get("kind") == "suggestions":
                suggestions = content.get("suggestions", [])
                
                if not suggestions:
                    st.write("(No suggestions generated)")
                else:
                    # Use a container for suggestions to keep them grouped
                    with st.container():
                        for item in suggestions:
                            if isinstance(item, dict):
                                domain_name = item.get("domain", "Unknown")
                                reason = item.get("reason", "")
                                st.markdown(f"- **{domain_name}** (_{reason}_)")
                            elif isinstance(item, str):
                                st.markdown(f"- `{item}`")

# Main Chat Loop
# We render history first
for msg in st.session_state.messages:
    display_msg(msg, is_active=False)

# Input Handling
if prompt := st.chat_input("Ask me about domains..."):
    # 1. Show User Message (Active)
    user_msg = {"role": "user", "content": prompt}
    st.session_state.messages.append(user_msg)
    display_msg(user_msg, is_active=True)

    # 2. Generate Response
    # Use a placeholder for the spinner to ensure it's cleared
    with st.spinner("Thinking (Llama 3)..."):
        try:
            response = st.session_state.router.handle_message(prompt)
        except Exception as e:
            response = {"kind": "error", "final_message": f"An error occurred: {str(e)}"}
    
    # 3. Show Bot Message (Active)
    bot_msg = {"role": "assistant", "content": response}
    st.session_state.messages.append(bot_msg)
    display_msg(bot_msg, is_active=True)
