import streamlit as st
import requests
from streamlit_lottie import st_lottie
import json
st.set_page_config(page_title="Defect Detection Chatbot", page_icon="🤖")

# Now, below this line, add all other Streamlit code like st.title, st_lottie, etc.

# Custom CSS for backgrounds and chat bubbles
st.markdown("""
    <style>
    body {
        background: linear-gradient(135deg, #fc466b, #3f5efb);
        color: #fff !important;
    }
    .stApp {
        background: linear-gradient(135deg, #fc466b 0%, #3f5efb 100%);
    }
    .bubble {
        padding: 16px;
        border-radius: 20px;
        margin-bottom: 12px;
        width: fit-content;
        max-width: 75%;
        font-size: 18px;
        line-height: 1.6;
        box-shadow: 0 2px 8px rgba(80,80,120,.13);
    }
    .user-bubble {
        background: #3f5efb;
        color: #fff;
        margin-left: auto;
        text-align: right;
        border-bottom-right-radius: 4px;
    }
    .bot-bubble {
        background: #fff;
        color: #222;
        margin-right: auto;
        border-bottom-left-radius: 4px;
    }
    .crazy-btn {
        background: linear-gradient(90deg, #ef32d9 0%, #89fffd 100%);
        color: #473f5e !important;
        border: none;
        font-size: 22px;
        font-weight: bold;
        border-radius: 30px;
        padding: 10px 48px;
        box-shadow: 0 4px 16px rgba(80,80,120,0.23);
        margin-top: 10px;
        transition: transform .1s;
    }
    .crazy-btn:hover {
        transform: scale(1.05) rotate(-2deg);
        filter: brightness(1.1);
    }
    </style>
""", unsafe_allow_html=True)

# Lottie animation function
def load_lottie_url(url):
    r = requests.get(url)
    if r.status_code != 200:
        return None
    return r.json()

# Lottie robot animation for header
lottie_robot = load_lottie_url("https://assets3.lottiefiles.com/packages/lf20_ydo1amjm.json")
st_lottie(lottie_robot, height=120, key="robot")

st.markdown(
    "<h1 style='text-align: center; font-size: 3rem; color: #fff; text-shadow: 2px 2px 20px #fc466b;'> Defect Detection <span style='color:#89fffd;'>RAG Chatbot</span></h1>",
    unsafe_allow_html=True)

# User input and chat history (session state)
if 'chat_history' not in st.session_state:
    st.session_state['chat_history'] = []

st.markdown("### <span style='color: #fff;'>Ask a question about your model setup:</span>", unsafe_allow_html=True)
user_query = st.text_input("", key="input", placeholder="Type your question here...")

if st.button("✨ Ask the Bot ✨", key="ask", help="Submit your question", use_container_width=True):
    if not user_query.strip():
        st.warning("Please enter a question.")
    else:
        with st.spinner("Thinking ..."):
            response = requests.post(
                "http://localhost:5000/ask",
                json={"query": user_query}
            )
            answer = response.json().get("answer", "No response.")
        # Add user question and bot answer to history
        st.session_state.chat_history.append(("user", user_query))
        st.session_state.chat_history.append(("bot", answer))
        # Fun confetti on response
        st.balloons()


# Show chat history with styled bubbles
for sender, msg in st.session_state.chat_history:
    if sender == "user":
        st.markdown(f"<div class='bubble user-bubble'>👤 {msg}</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='bubble bot-bubble'>🤖 {msg}</div>", unsafe_allow_html=True)
