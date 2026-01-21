import streamlit as st
from supervisor import route_query
from code_analyzer import CodeAnalyzer
from dotenv import load_dotenv
import os
import io
import contextlib

load_dotenv()

st.set_page_config(
    page_title="AI Code Tutor - Chatbot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Chatbot CSS styling
st.markdown("""
<style>
    body { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 12px;
        margin-bottom: 20px;
        color: white;
        text-align: center;
    }
    .chat-container {
        max-width: 900px;
        margin: 0 auto;
    }
    .user-message {
        background: #667eea;
        color: white;
        padding: 12px 15px;
        border-radius: 12px;
        margin: 10px 0;
        text-align: right;
        width: fit-content;
        margin-left: auto;
        margin-right: 0;
        max-width: 80%;
    }
    .agent-message {
        background: #f0f0f0;
        color: #333;
        padding: 12px 15px;
        border-radius: 12px;
        margin: 10px 0;
        text-align: left;
        width: fit-content;
        margin-right: auto;
        margin-left: 0;
        max-width: 80%;
        border-left: 4px solid #667eea;
    }
    .agent-tag {
        background: #764ba2;
        color: white;
        padding: 3px 8px;
        border-radius: 5px;
        font-size: 0.8em;
        font-weight: bold;
        margin-top: 5px;
        display: inline-block;
    }
    .input-area {
        position: fixed;
        bottom: 0;
        left: 0;
        right: 0;
        background: white;
        padding: 20px;
        border-top: 2px solid #667eea;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>🤖 AI Code Tutor Chatbot</h1>
    <p>Ask any coding question - Get instant answers from specialized agents</p>
</div>
""", unsafe_allow_html=True)

# Initialize chat history
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "code_analyzer" not in st.session_state:
    st.session_state.code_analyzer = CodeAnalyzer()

if "error_info" not in st.session_state:
    st.session_state.error_info = None

if "hint_level" not in st.session_state:
    st.session_state.hint_level = 0

# Display chat history
st.markdown("<div class='chat-container'>", unsafe_allow_html=True)

for message in st.session_state.chat_history:
    if message["type"] == "user":
        st.markdown(f"<div class='user-message'>{message['content']}</div>", unsafe_allow_html=True)
    else:
        agent_name = message.get("agent", "Agent")
        st.markdown(f"""
        <div class='agent-message'>
            {message['content']}
            <div class='agent-tag'>🤖 {agent_name}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)

# Code Error Detection Section
st.markdown("---")
st.markdown("### 🐛 Code Error Detector with Progressive Hints")

code_input = st.text_area(
    "Paste your code here to get hints on errors:",
    placeholder="# Enter Python code\nx = 5\nprint(y)  # This will error",
    height=150,
    key="code_error_input"
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    if st.button("🔍 Analyze Code", use_container_width=True):
        if code_input.strip():
            st.session_state.error_info = st.session_state.code_analyzer.detect_error(code_input)
            st.session_state.hint_level = 0
            st.rerun()

with col2:
    if st.button("💡 Get Hint 1", use_container_width=True):
        if st.session_state.error_info:
            st.session_state.hint_level = max(1, st.session_state.hint_level)
            st.rerun()

with col3:
    if st.button("🔎 Get Hint 2", use_container_width=True):
        if st.session_state.error_info:
            st.session_state.hint_level = max(2, st.session_state.hint_level)
            st.rerun()

with col4:
    if st.button("✅ Full Solution", use_container_width=True):
        if st.session_state.error_info:
            st.session_state.hint_level = 3
            st.rerun()

# Display error analysis results
if st.session_state.error_info:
    error_info = st.session_state.error_info
    
    if error_info["has_error"]:
        st.error("❌ **Error Detected!**")
        
        # Show errors
        for err in error_info["errors"][:1]:  # Show first error
            st.write(f"**{err.get('type', 'Error')}**: {err.get('message', 'Unknown error')}")
            if err.get('line'):
                st.write(f"Line {err['line']}")
        
        # Show progressive hints
        if st.session_state.hint_level >= 1:
            st.info(st.session_state.code_analyzer.get_hint_1(error_info))
        
        if st.session_state.hint_level >= 2:
            st.warning(st.session_state.code_analyzer.get_hint_2(error_info))
        
        if st.session_state.hint_level >= 3:
            st.success(st.session_state.code_analyzer.get_full_solution(error_info))
            
            # Add follow-up for learning
            st.markdown("**Next Steps:**")
            st.markdown("1. Compare the fixed code with your original")
            st.markdown("2. Try similar code patterns to practice")
            st.markdown("3. Ask the chatbot below for more examples")
    else:
        st.success("✅ **No errors found!** Your code looks good.")

st.markdown("</div>", unsafe_allow_html=True)

# Chat section
st.markdown("---")
st.markdown("### 💬 Chat with AI Code Tutor")

col1, col2 = st.columns([5, 1])

with col1:
    user_input = st.text_input(
        "Ask a coding question...",
        placeholder="e.g., How do I reverse a list? | Write code to sort numbers | What is a decorator?",
        key="chat_input"
    )

with col2:
    send_button = st.button("Send", use_container_width=True, key="send_btn")

# Process user input
if send_button and user_input.strip():
    # Add user message to history
    st.session_state.chat_history.append({
        "type": "user",
        "content": user_input
    })
    
    # Get response from agent (pass conversation history for context awareness)
    with st.spinner("🔄 Agent thinking..."):
        try:
            result = route_query(user_input, st.session_state.chat_history[:-1])
            
            # Extract agent response
            agent_name = result.get("agent_used", "ExplainerAgent")
            
            # Get the actual answer from the appropriate key
            agent_answer = ""
            if "logic_output" in result:
                agent_answer = result["logic_output"]
            elif "code_output" in result:
                agent_answer = result["code_output"]
            elif "debug_output" in result:
                agent_answer = result["debug_output"]
            elif "optimizer_output" in result:
                agent_answer = result["optimizer_output"]
            elif "explainer_output" in result:
                agent_answer = result["explainer_output"]
            else:
                agent_answer = "No response generated"
            
            # Add agent message to history
            st.session_state.chat_history.append({
                "type": "agent",
                "content": agent_answer,
                "agent": agent_name
            })
            
            st.rerun()
            
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")

# Clear chat button
if st.session_state.chat_history:
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()
     
