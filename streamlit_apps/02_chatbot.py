import streamlit as st
from datetime import datetime

# st.set_page_config() with page_icon — sets browser tab icon (emoji or image URL)
# MUST be the first Streamlit command in the script
st.set_page_config(page_title="AI Chatbot", page_icon="🤖")

# st.title() — large heading at top of page
st.title("🤖 AI Chatbot Interface")

# st.caption() — small gray text (like a subtitle or footnote)
# UI: Appears just below title in lighter, smaller font
st.caption("This UI pattern is used for all chatbot demos in the course")

# ── Initialize Session State ──────────────────────────────
# st.session_state — dictionary-like object that persists across page reruns
# CRITICAL: Streamlit re-runs entire script on every interaction
# Without session_state, variables would reset to [] on every button click!

# Check if "messages" key exists; if not, create it
# This only happens once when app first loads
if "messages" not in st.session_state:
    st.session_state.messages = []  # List to store all chat messages

if "total_tokens" not in st.session_state:
    st.session_state.total_tokens = 0  # Counter for estimated tokens used

# ── Sidebar: Stats ────────────────────────────────────────
# st.sidebar — creates left panel (collapsible on mobile)
with st.sidebar:
    st.header("📊 Session Stats")
    
    # st.metric() — displays KPI card
    # len(st.session_state.messages) — counts how many messages in chat
    # UI: Card showing "Messages: 5" (updates as conversation grows)
    st.metric("Messages", len(st.session_state.messages))
    
    # Shows estimated token count (updates after each response)
    st.metric("Total Tokens (est.)", st.session_state.total_tokens)
    
    # st.button() — clickable button
    # Returns True when clicked
    if st.button("🗑 Clear Conversation"):
        # Reset session state variables to empty
        st.session_state.messages = []
        st.session_state.total_tokens = 0
        
        # st.rerun() — forces Streamlit to re-execute the entire script immediately
        # This refreshes the UI to show the cleared conversation
        st.rerun()

# ── Display Chat History ──────────────────────────────────
# Loop through all stored messages and display them
for message in st.session_state.messages:
    # st.chat_message() — creates a chat bubble with avatar
    # role can be "user" (person icon) or "assistant" (robot icon)
    # UI: Message bubble on left (assistant) or right (user) with appropriate icon
    with st.chat_message(message["role"]):
        # st.markdown() — displays the message text (supports formatting)
        st.markdown(message["content"])
        
        # If timestamp exists, show it in small gray text
        if "timestamp" in message:
            # st.caption() — small gray text below the message
            # UI: "14:35:22" in light gray below message
            st.caption(f"_{message['timestamp']}_")

# ── Chat Input ────────────────────────────────────────────
# st.chat_input() — creates text input box at bottom of screen (like ChatGPT)
# := (walrus operator) — assigns value AND checks if it's not empty
# This runs only when user types something and presses Enter
# UI: Text box fixed at bottom with placeholder text, sends on Enter key
if prompt := st.chat_input("Ask me anything about AI Engineering..."):
    # User just sent a message — add it to session state
    st.session_state.messages.append({
        "role": "user",  # Identifies this as user message (shows person icon)
        "content": prompt,  # The actual text the user typed
        "timestamp": datetime.now().strftime("%H:%M:%S")  # Current time (HH:MM:SS)
    })
    
    # Display the user's message immediately
    # st.chat_message("user") — creates user bubble (person icon on right)
    with st.chat_message("user"):
        st.markdown(prompt)

    # ── Simulate AI response (replace with actual API call in GenAI module) ──
    # st.chat_message("assistant") — creates AI bubble (robot icon on left)
    with st.chat_message("assistant"):
        # st.spinner() — shows animated loading spinner while code runs
        # UI: Small spinning icon with "Thinking..." text
        with st.spinner("Thinking..."):
            import time; time.sleep(0.5)  # Simulate processing delay
        
        # Simulated response based on keywords in user's prompt
        # In real chatbot, this would be replaced with API call to Claude/GPT
        if "rag" in prompt.lower():
            response = "RAG (Retrieval-Augmented Generation) combines a retrieval system with an LLM. When you ask a question, it: 1) retrieves relevant documents from a vector database, 2) adds them to the LLM's context, 3) generates a grounded answer. We cover this in depth in the RAG module!"
        elif "agent" in prompt.lower():
            response = "Agents are LLMs that can use tools and take actions autonomously. They decide which tools to call based on the task. We'll build these in the Agents module using LangGraph and CrewAI!"
        else:
            response = f"You asked: '{prompt}'. In this demo, I'm simulating responses. In the GenAI module, this will call the actual Claude API!"
        
        # Display the AI response
        st.markdown(response)
        
        # Estimate tokens used (rough approximation: 1 token ≈ 4 characters)
        estimated_tokens = (len(prompt) + len(response)) // 4
        # Add to running total in session state (persists across reruns)
        st.session_state.total_tokens += estimated_tokens
    
    # Save the AI response to session state so it appears on next rerun
    st.session_state.messages.append({
        "role": "assistant",  # Identifies this as AI message (shows robot icon)
        "content": response,
        "timestamp": datetime.now().strftime("%H:%M:%S")
    })