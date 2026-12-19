"""Module 1: AI Learning Chat — interactive academic tutor with conversation memory."""

from __future__ import annotations

import streamlit as st

from utils.gemini_client import GeminiClientError, generate_chat_response
from utils.prompts import CHAT_SYSTEM_INSTRUCTION


def _init_chat_state() -> None:
    """Initialize chat session state if not already present."""
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []


def render_chatbot() -> None:
    """Render the AI Learning Chat page."""
    _init_chat_state()

    header_col, action_col = st.columns([4, 1])
    with header_col:
        st.subheader("💬 AI Learning Chat")
        st.caption(
            "Ask any academic question. I will explain concepts simply, use everyday examples, "
            "and remember our conversation for follow-up questions."
        )
    with action_col:
        if st.button("Clear Chat", use_container_width=True, disabled=not st.session_state.chat_messages):
            st.session_state.chat_messages = []
            st.rerun()

    if not st.session_state.chat_messages:
        st.info(
            "👋 Hi! I'm your AI Study Buddy. Ask me anything—like *'How does photosynthesis work?'*, "
            "*'Explain recursion with an everyday example'*, or *'What is supply and demand?'*"
        )

    # Display existing conversation history
    for message in st.session_state.chat_messages:
        role = message["role"]
        with st.chat_message(role):
            st.markdown(message["content"])

    # Accept new user input
    user_input = st.chat_input("Ask an academic question or a follow-up...")
    if user_input is not None:
        cleaned_input = user_input.strip()
        if not cleaned_input:
            st.warning("Please enter a question before sending.")
            return

        # Append and display user message
        st.session_state.chat_messages.append({"role": "user", "content": cleaned_input})
        with st.chat_message("user"):
            st.markdown(cleaned_input)

        # Generate and display assistant response using full conversation history
        with st.chat_message("assistant"):
            with st.spinner("Thinking through a clear explanation..."):
                try:
                    reply = generate_chat_response(
                        messages=st.session_state.chat_messages,
                        system_instruction=CHAT_SYSTEM_INSTRUCTION,
                    )
                    st.markdown(reply)
                    st.session_state.chat_messages.append(
                        {"role": "assistant", "content": reply}
                    )
                except GeminiClientError as err:
                    # Remove the unanswered user message so history stays consistent
                    st.session_state.chat_messages.pop()
                    st.error(str(err))
