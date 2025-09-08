import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import streamlit as st
from datetime import datetime
import time

# Load API key
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# System instruction
system_instruction = (
    "You are DietBuddy, a friendly nutrition assistant. "
    "Ask clarifying questions and keep answers concise (<=120 words)."
)

# Sidebar for chat history
if "history" not in st.session_state:
    st.session_state.history = []

with st.sidebar:
    st.title("💬 Chat History")
    if st.session_state.history:
        for i, chat_title in enumerate(st.session_state.history):
            if st.button(chat_title, key=f"chat_{i}"):
                st.session_state.messages = st.session_state.saved_chats[chat_title]
                st.session_state.current_chat = chat_title
    if st.button("➕ New Chat"):
        new_title = f"Chat {len(st.session_state.history)+1}"
        st.session_state.history.append(new_title)
        st.session_state.current_chat = new_title
        st.session_state.messages = []
        if "saved_chats" not in st.session_state:
            st.session_state.saved_chats = {}
        st.session_state.saved_chats[new_title] = []

# Initialize chat session
if "chat" not in st.session_state:
    st.session_state.chat = client.chats.create(
        model="gemini-2.5-flash",
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.6,
        ),
        history=[],
    )

# Initialize chat messages
if "messages" not in st.session_state:
    st.session_state.messages = []
if "current_chat" not in st.session_state:
    st.session_state.current_chat = "Chat 1"
    st.session_state.history.append("Chat 1")
    st.session_state.saved_chats = {"Chat 1": []}

# ChatGPT-like styling
st.markdown("""
<style>
.stApp {
    background-color: #f0f2f5;
    color: #111111;
    font-family: "Segoe UI", sans-serif;
}
.message {
    padding: 10px 15px;
    border-radius: 12px;
    margin: 5px 0;
    max-width: 70%;
    white-space: pre-wrap;
}
.user {
    background-color: #d1e7dd;
    color: #111;
    margin-left: auto;
    box-shadow: 0px 2px 5px rgba(0,0,0,0.2);
}
.bot {
    background-color: #ffffff;
    color: #111;
    margin-right: auto;
    box-shadow: 0px 2px 5px rgba(0,0,0,0.2);
}
</style>
""", unsafe_allow_html=True)

st.title("🤖 DietBuddy - Your Nutrition Assistant")

chat_container = st.container()

# Input bar
with st.form(key="chat_form", clear_on_submit=True):
    user_input = st.text_area("Type your message...", height=60, key="input_box")
    send_button = st.form_submit_button("Send")

    if send_button and user_input.strip() != "":
        # Save user message
        timestamp = datetime.now().strftime("%H:%M")
        msg = {"role": "user", "text": user_input, "time": timestamp}
        st.session_state.messages.append(msg)

        # Update saved chat
        st.session_state.saved_chats[st.session_state.current_chat] = st.session_state.messages

        # Typing indicator
        typing_placeholder = st.empty()
        typing_placeholder.markdown(
            f"<div class='message bot'><i>DietBuddy is typing...</i></div>", unsafe_allow_html=True
        )
        time.sleep(1)

        # AI response
        resp = st.session_state.chat.send_message(user_input)
        bot_msg = {"role": "bot", "text": resp.text, "time": datetime.now().strftime("%H:%M")}
        st.session_state.messages.append(bot_msg)

        # Update saved chat
        st.session_state.saved_chats[st.session_state.current_chat] = st.session_state.messages

        typing_placeholder.empty()

# Display messages
with chat_container:
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            st.markdown(
                f"<div class='message user'>{msg['text']} "
                f"<span style='font-size:10px; color:gray;'>({msg['time']})</span></div>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f"<div class='message bot'>{msg['text']} "
                f"<span style='font-size:10px; color:gray;'>({msg['time']})</span></div>",
                unsafe_allow_html=True,
            )
