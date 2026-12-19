"""Module 2: Topic Simplifier — structured explanations tailored to difficulty level."""

from __future__ import annotations

import streamlit as st

from utils.gemini_client import GeminiClientError, generate_text
from utils.prompts import build_simplifier_prompt

DIFFICULTY_LEVELS = ["Beginner", "Intermediate", "Advanced"]


def _init_simplifier_state() -> None:
    """Initialize topic simplifier session state."""
    if "simplifier_result" not in st.session_state:
        st.session_state.simplifier_result = None
    if "simplifier_meta" not in st.session_state:
        st.session_state.simplifier_meta = None


def render_topic_simplifier() -> None:
    """Render the Topic Simplifier page."""
    _init_simplifier_state()

    st.subheader("📘 Topic Simplifier")
    st.caption(
        "Enter any difficult academic topic to receive a structured, easy-to-follow breakdown "
        "tailored to your current learning level."
    )

    with st.form("topic_simplifier_form", clear_on_submit=False):
        col1, col2 = st.columns([2, 1])
        with col1:
            topic = st.text_input(
                "Topic Name *",
                placeholder="e.g., Quantum Entanglement, Neural Networks, Photosynthesis",
            )
        with col2:
            subject = st.text_input(
                "Subject (Optional)",
                placeholder="e.g., Physics, Computer Science, Biology",
            )

        difficulty = st.radio(
            "Difficulty Level",
            options=DIFFICULTY_LEVELS,
            horizontal=True,
            help=(
                "Beginner: everyday language, no prior knowledge. "
                "Intermediate: key terms + practical applications. "
                "Advanced: deeper technical rigor."
            ),
        )

        submitted = st.form_submit_button("Simplify Topic", type="primary", use_container_width=True)

    if submitted:
        if not topic.strip():
            st.warning("Please enter a topic name to simplify.")
        else:
            prompt = build_simplifier_prompt(topic=topic, subject=subject, difficulty=difficulty)
            with st.spinner(f"Creating a {difficulty.lower()}-level explanation for '{topic.strip()}'..."):
                try:
                    explanation = generate_text(prompt, temperature=0.6)
                    st.session_state.simplifier_result = explanation
                    st.session_state.simplifier_meta = {
                        "topic": topic.strip(),
                        "subject": subject.strip(),
                        "difficulty": difficulty,
                    }
                except GeminiClientError as err:
                    st.error(str(err))

    if st.session_state.simplifier_result and st.session_state.simplifier_meta:
        meta = st.session_state.simplifier_meta
        st.divider()
        badge_parts = [f"**Topic:** {meta['topic']}", f"**Level:** {meta['difficulty']}"]
        if meta["subject"]:
            badge_parts.insert(1, f"**Subject:** {meta['subject']}")
        st.markdown(" &nbsp;|&nbsp; ".join(badge_parts))

        with st.container(border=True):
            st.markdown(st.session_state.simplifier_result)
