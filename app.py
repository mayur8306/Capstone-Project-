"""AI Study Buddy — An AI-Powered Personalized Learning Assistant (Streamlit App)."""

from __future__ import annotations

import streamlit as st

from modules.chatbot import render_chatbot
from modules.quiz_generator import render_quiz_generator
from modules.resource_recommender import render_resource_recommender
from modules.topic_simplifier import render_topic_simplifier
from utils.gemini_client import get_gemini_config, is_api_configured

PAGES = [
    "Home",
    "AI Learning Chat",
    "Topic Simplifier",
    "Quiz Generator",
    "Resource Recommender",
    "About Project",
]


def _inject_custom_css() -> None:
    """Apply clean, minimal educational dashboard styling."""
    st.markdown(
        """
        <style>
        .main .block-container {
            padding-top: 2rem;
            padding-bottom: 2.5rem;
            max-width: 1100px;
        }
        .hero-box {
            background: linear-gradient(135deg, #1E3A8A 0%, #2563EB 100%);
            color: #FFFFFF;
            padding: 2rem 2.25rem;
            border-radius: 14px;
            box-shadow: 0 6px 18px rgba(30, 58, 138, 0.14);
            margin-bottom: 1.5rem;
        }
        .hero-box h1 {
            color: #FFFFFF;
            font-size: 2rem;
            margin: 0 0 0.4rem 0;
        }
        .hero-box p {
            color: #E2E8F0;
            font-size: 1.02rem;
            margin: 0;
            line-height: 1.55;
        }
        .feature-card {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 1.25rem 1.25rem 0.9rem 1.25rem;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
            min-height: 145px;
            margin-bottom: 0.5rem;
        }
        .feature-card h4 {
            color: #1E3A8A;
            margin: 0 0 0.45rem 0;
            font-size: 1.08rem;
        }
        .feature-card p {
            color: #475569;
            font-size: 0.93rem;
            margin: 0;
            line-height: 1.5;
        }
        .sdg-banner {
            background-color: #EFF6FF;
            border-left: 4px solid #1D4ED8;
            padding: 1rem 1.25rem;
            border-radius: 8px;
            color: #1E293B;
            margin-top: 1rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _init_navigation() -> None:
    """Initialize navigation state."""
    if "current_page" not in st.session_state:
        st.session_state.current_page = "Home"


def _navigate_to(page: str) -> None:
    """Switch active page cleanly."""
    st.session_state.current_page = page


def _clear_all_session() -> None:
    """Reset all feature states while keeping navigation clean."""
    keys_to_keep = {"current_page"}
    for key in list(st.session_state.keys()):
        if key not in keys_to_keep:
            del st.session_state[key]


def render_home() -> None:
    """Render the main dashboard homepage."""
    st.markdown(
        """
        <div class="hero-box">
            <h1>🎓 AI Study Buddy</h1>
            <p><strong>Your Personal AI Learning Companion</strong></p>
            <p style="margin-top: 0.6rem;">
                Understand complex academic concepts faster with personalized explanations,
                interactive tutoring, practice quizzes, and curated study resources powered by Google Gemini.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Explore Learning Tools")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            """
            <div class="feature-card">
                <h4>💬 AI Learning Chat</h4>
                <p>Chat with a friendly AI tutor that explains concepts in simple language, uses everyday examples, and remembers your follow-up questions.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.button(
            "Open AI Learning Chat",
            key="home_btn_chat",
            use_container_width=True,
            on_click=_navigate_to,
            args=("AI Learning Chat",),
        )

        st.markdown(
            """
            <div class="feature-card" style="margin-top: 1rem;">
                <h4>📝 Quiz Generator</h4>
                <p>Generate custom multiple-choice quizzes on any topic, submit your answers for automatic Python scoring, and review explanations.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.button(
            "Open Quiz Generator",
            key="home_btn_quiz",
            use_container_width=True,
            on_click=_navigate_to,
            args=("Quiz Generator",),
        )

    with col2:
        st.markdown(
            """
            <div class="feature-card">
                <h4>📘 Topic Simplifier</h4>
                <p>Break down tough subjects into structured sections—introduction, simple explanation, key concepts, real-world example, and summary.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.button(
            "Open Topic Simplifier",
            key="home_btn_simplifier",
            use_container_width=True,
            on_click=_navigate_to,
            args=("Topic Simplifier",),
        )

        st.markdown(
            """
            <div class="feature-card" style="margin-top: 1rem;">
                <h4>🔎 Resource Recommender</h4>
                <p>Discover relevant learning websites, official documentation, books, video platforms, and search terms matched to your level.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.button(
            "Open Resource Recommender",
            key="home_btn_resources",
            use_container_width=True,
            on_click=_navigate_to,
            args=("Resource Recommender",),
        )

    st.divider()
    st.markdown("### How It Works")
    step1, step2, step3 = st.columns(3)
    with step1:
        with st.container(border=True):
            st.markdown("**1. Choose a Tool**")
            st.caption("Pick Chat, Topic Simplifier, Quiz Generator, or Resource Recommender from the sidebar or cards above.")
    with step2:
        with st.container(border=True):
            st.markdown("**2. Set Your Level**")
            st.caption("Enter your topic or question and choose Beginner, Intermediate, or Advanced difficulty.")
    with step3:
        with st.container(border=True):
            st.markdown("**3. Learn & Practice**")
            st.caption("Read clear explanations, test yourself with interactive quizzes, and explore curated study materials.")

    st.markdown(
        """
        <div class="sdg-banner">
            <strong>🌍 Aligned with UN SDG 4 – Quality Education</strong><br>
            AI Study Buddy supports accessible, inclusive, and personalized learning by adapting complex
            academic topics to each student's pace and background.
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_about() -> None:
    """Render the About Project page."""
    st.subheader("ℹ️ About AI Study Buddy")

    with st.container(border=True):
        st.markdown("#### Project Name")
        st.write("**AI Study Buddy – An AI-Powered Personalized Learning Assistant**")

        st.markdown("#### Problem Statement")
        st.write(
            "Students frequently struggle to understand complex academic concepts because traditional "
            "learning resources may not explain topics according to individual learning levels. "
            "Finding suitable explanations, practice questions, and reliable learning resources also takes significant time."
        )

        st.markdown("#### Proposed Solution")
        st.write(
            "AI Study Buddy is a Generative AI-powered learning assistant that helps students understand "
            "academic concepts through personalized explanations, interactive tutor conversations, "
            "automatically generated multiple-choice quizzes, and curated learning resource recommendations."
        )

    col1, col2 = st.columns(2)
    with col1:
        with st.container(border=True):
            st.markdown("#### Technology Stack")
            st.markdown(
                """
                - **Language:** Python
                - **Frontend:** Streamlit
                - **AI Model:** Google Gemini API
                - **SDK:** Official `google-genai` Python SDK
                - **State Management:** Python dictionaries & Streamlit Session State
                - **Version Control:** Git & GitHub
                """
            )

        with st.container(border=True):
            st.markdown("#### SDG 4 Alignment")
            st.write(
                "This project supports **Sustainable Development Goal 4 (Quality Education)** by making "
                "personalized tutoring, concept simplification, and self-assessment accessible to learners "
                "regardless of their starting level."
            )

    with col2:
        with st.container(border=True):
            st.markdown("#### Main Features")
            st.markdown(
                """
                - **AI Learning Chat:** Contextual academic tutor with conversation memory.
                - **Topic Simplifier:** 6-part structured explanations for Beginner, Intermediate, and Advanced learners.
                - **AI Quiz Generator:** Interactive MCQs with Python-verified scoring and explanations.
                - **Resource Recommender:** Categorized study materials and search terms without invented URLs.
                """
            )

        with st.container(border=True):
            st.markdown("#### Future Scope")
            st.markdown(
                """
                - Exportable study notes and quiz summaries.
                - Multi-language support for regional learners.
                - Topic-wise study progress tracking within a session.
                - Flashcard generation mode for quick exam revision.
                """
            )


def main() -> None:
    """Main Streamlit entry point."""
    st.set_page_config(
        page_title="AI Study Buddy",
        page_icon="🎓",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    _inject_custom_css()
    _init_navigation()

    with st.sidebar:
        st.title("🎓 AI Study Buddy")
        st.caption("Personalized Learning Assistant")
        st.divider()

        selected_page = st.radio(
            "Navigation",
            options=PAGES,
            index=PAGES.index(st.session_state.current_page),
        )
        if selected_page != st.session_state.current_page:
            st.session_state.current_page = selected_page
            st.rerun()

        st.divider()
        if st.button("Clear Session", use_container_width=True, help="Reset chat, quiz, and saved outputs"):
            _clear_all_session()
            st.rerun()

        _, model_name = get_gemini_config()
        st.caption(f"Model: `{model_name}`")
        if not is_api_configured():
            st.warning(
                "API key not set. Add `GEMINI_API_KEY` in `.env` (or `.streamlit/secrets.toml`) to enable AI features."
            )

    page = st.session_state.current_page
    if page == "Home":
        render_home()
    elif page == "AI Learning Chat":
        render_chatbot()
    elif page == "Topic Simplifier":
        render_topic_simplifier()
    elif page == "Quiz Generator":
        render_quiz_generator()
    elif page == "Resource Recommender":
        render_resource_recommender()
    elif page == "About Project":
        render_about()


if __name__ == "__main__":
    main()
