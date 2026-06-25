"""
Streamlit frontend - chat interface + a quick fee-calculator form, talking to the FastAPI backend.

Run with: streamlit run streamlit_app.py
(make sure the FastAPI backend is already running on port 8000)
"""

import uuid
import requests
import streamlit as st

API_URL = "http://localhost:8000"

st.set_page_config(page_title="UET University Assistant", page_icon="🎓", layout="wide")

st.markdown(
    """
    <style>
    .main-header {
        background: linear-gradient(90deg, #0b3d91, #1a5fb4);
        color: white;
        padding: 1.5rem 2rem;
        border-radius: 10px;
        margin-bottom: 1.5rem;
    }
    .main-header h1 { margin: 0; font-size: 1.6rem; }
    .main-header p { margin: 0.2rem 0 0 0; opacity: 0.85; font-size: 0.95rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="main-header">
      <h1>UET Lahore — University Assistant</h1>
      <p>Ask about policies and regulations, or get a fee estimate</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = []


def send_message(message: str) -> str:
    response = requests.post(
        f"{API_URL}/chat",
        json={"session_id": st.session_state.session_id, "message": message},
        timeout=60,
    )
    return response.json()["reply"]


with st.sidebar:
    st.subheader("Quick Fee Estimate")
    program = st.selectbox("Program", ["Morning", "Weekend"])
    semester = st.number_input("Semester", min_value=1, max_value=8, value=1, step=1)

    if st.button("Calculate Fee", use_container_width=True):
        question = f"What is the fee for the {program} program, semester {semester}?"
        with st.spinner("Calculating..."):
            reply = send_message(question)
        st.session_state.messages.append(("user", question))
        st.session_state.messages.append(("assistant", reply))

    st.divider()
    st.caption("Powered by Groq Llama 3.1 + LangChain RAG")
    st.caption(f"Session: {st.session_state.session_id[:8]}")

for role, content in st.session_state.messages:
    with st.chat_message(role):
        st.write(content)

user_input = st.chat_input("Ask about UET policies or fees...")
if user_input:
    st.session_state.messages.append(("user", user_input))
    with st.chat_message("user"):
        st.write(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            reply = send_message(user_input)
        st.write(reply)
    st.session_state.messages.append(("assistant", reply))
