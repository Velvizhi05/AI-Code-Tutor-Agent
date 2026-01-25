import streamlit as st
from supervisor import route_query

st.set_page_config("AI Code Tutor", "🤖", layout="centered")

st.markdown("""
<style>
.chat {
    max-width: 800px;
    margin: auto;
}
.user {
    background:black;
    color:white;
    padding:12px;
    border-radius:15px;
    margin:8px 0;
    text-align:right;
}
.bot {
    background:black;
    padding:12px;
    border-radius:15px;
    margin:8px 0;
}
.agent {
    font-size:0.7em;
    color:green;
}
</style>
""", unsafe_allow_html=True)

st.title("🤖 AI Code Tutor (ChatGPT-Style)")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat
for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.markdown(f"<div class='user'>{msg['content']}</div>", unsafe_allow_html=True)
    else:
        st.markdown(
            f"<div class='bot'><div class='agent'>{msg['agent']}</div>{msg['content']}</div>",
            unsafe_allow_html=True
        )

# Input
user_input = st.chat_input("Ask anything about code...")

if user_input:
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    history_text = "\n".join(
        [f"{m['role']}: {m['content']}" for m in st.session_state.messages]
    )

    result = route_query(user_input, history_text)

    st.session_state.messages.append({
        "role": "assistant",
        "agent": result["agent"],
        "content": result["reply"]
    })

    st.rerun()
