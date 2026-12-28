"""Streamlit frontend for interacting with the TheraBot chatbot."""

import os

import requests
import streamlit as st

BACKEND_URL = os.getenv(
    "BACKEND_URL",
    "http://localhost:5000",
)
st.title("Welcome to your AI therapist")
st.write("Are you feeling OK? Feel free I can help you")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

user_input = st.text_input("You:", key="input")

if st.button("Send") and user_input:
    response = requests.post(
        f"{BACKEND_URL}/chat",
        json={"message": user_input},
        timeout=180,
    )
    st.session_state.chat_history.append(("You", user_input))
    bot_reply = response.json()["reply"]
    st.session_state.chat_history.append(("Bot", bot_reply))

for sender, message in st.session_state.chat_history:
    if sender == "You":
        st.markdown(f"**You:** {message}")
    else:
        st.markdown(f"**Bot:** {message}")
