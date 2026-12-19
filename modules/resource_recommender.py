"""Module 4: Learning Resource Recommender — curated study materials without invented URLs."""

from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlparse

import streamlit as st

from utils.gemini_client import GeminiClientError, generate_json
from utils.prompts import build_resource_prompt

DIFFICULTY_LEVELS = ["Beginner", "Intermediate", "Advanced"]
URL_PATTERN = re.compile(r"^https?://[^\s/$.?#].[^\s]*$", re.IGNORECASE)


def _sanitize_url(url: str) -> str:
    """Keep only clean, top-level or well-formed http(s) URLs; discard uncertain deep links."""
    cleaned = (url or "").strip()
    if not cleaned or not URL_PATTERN.match(cleaned):
        return ""
    parsed = urlparse(cleaned)
    if parsed.scheme not in ("http", "https") or not parsed.netloc or "example.com" in parsed.netloc.lower():
        return ""
    return cleaned


def validate_resources_data(data: Any) -> tuple[list[dict[str, str]], list[str]]:
    """Validate and normalize resource recommendations JSON from Gemini."""
    if not isinstance(data, dict):
        raise GeminiClientError(
            "The recommendations could not be formatted properly. Please try again."
        )

    raw_resources = data.get("resources", [])
    if not isinstance(raw_resources, list) or not raw_resources:
        raise GeminiClientError(
            "No learning resources were returned. Please try again with a clearer topic."
        )

    resources: list[dict[str, str]] = []
    for item in raw_resources:
        if not isinstance(item, dict):
            continue
        name = str(item.get("name", "")).strip()
        if not name:
            continue
        category = str(item.get("category", "Learning Resource")).strip() or "Learning Resource"
        description = str(item.get("description", "")).strip()
        why_useful = str(item.get("why_useful", "")).strip()
        url = _sanitize_url(str(item.get("url", "")))
        search_query = str(item.get("search_query", "")).strip() or name

        resources.append(
            {
                "name": name,
                "category": category,
                "description": description,
                "why_useful": why_useful,
                "url": url,
                "search_query": search_query,
            }
        )

    if not resources:
        raise GeminiClientError(
            "No valid learning resources were found. Please try again."
        )

    raw_terms = data.get("search_terms", [])
    search_terms = [str(term).strip() for term in raw_terms if str(term).strip()] if isinstance(raw_terms, list) else []

    return resources, search_terms


def _init_resource_state() -> None:
    """Initialize resource recommender session state."""
    if "recommended_resources" not in st.session_state:
        st.session_state.recommended_resources = None
    if "recommended_search_terms" not in st.session_state:
        st.session_state.recommended_search_terms = []
    if "resource_meta" not in st.session_state:
        st.session_state.resource_meta = None


def render_resource_recommender() -> None:
    """Render the Learning Resource Recommender page."""
    _init_resource_state()

    st.subheader("🔎 Learning Resource Recommender")
    st.caption(
        "Discover curated websites, official documentation, books, video platforms, "
        "and search terms tailored to your topic and level."
    )

    with st.form("resource_recommender_form"):
        col1, col2 = st.columns([2, 1])
        with col1:
            topic = st.text_input(
                "Topic Name *",
                placeholder="e.g., Linear Algebra, Machine Learning, Organic Chemistry",
            )
        with col2:
            subject = st.text_input(
                "Subject",
                placeholder="e.g., Mathematics, Computer Science",
            )

        difficulty = st.radio(
            "Difficulty Level",
            options=DIFFICULTY_LEVELS,
            horizontal=True,
        )

        submitted = st.form_submit_button(
            "Recommend Resources",
            type="primary",
            use_container_width=True,
        )

    if submitted:
        if not topic.strip():
            st.warning("Please enter a topic name to get resource recommendations.")
        else:
            prompt = build_resource_prompt(topic=topic, subject=subject, difficulty=difficulty)
            with st.spinner(f"Finding {difficulty.lower()} learning resources for '{topic.strip()}'..."):
                try:
                    raw_data = generate_json(prompt, temperature=0.4)
                    resources, search_terms = validate_resources_data(raw_data)
                    st.session_state.recommended_resources = resources
                    st.session_state.recommended_search_terms = search_terms
                    st.session_state.resource_meta = {
                        "topic": topic.strip(),
                        "subject": subject.strip(),
                        "difficulty": difficulty,
                    }
                except GeminiClientError as err:
                    st.error(str(err))

    resources = st.session_state.recommended_resources
    if not resources:
        return

    meta = st.session_state.resource_meta or {}
    st.divider()
    header_parts = [f"**Topic:** {meta.get('topic', '')}", f"**Level:** {meta.get('difficulty', '')}"]
    if meta.get("subject"):
        header_parts.insert(1, f"**Subject:** {meta['subject']}")
    st.markdown(" &nbsp;|&nbsp; ".join(header_parts))

    # Render resource cards in a clean 2-column grid
    for i in range(0, len(resources), 2):
        cols = st.columns(2)
        for col_idx, res in enumerate(resources[i : i + 2]):
            with cols[col_idx]:
                with st.container(border=True):
                    st.markdown(f"**{res['name']}**")
                    st.caption(f"Category: {res['category']}")
                    if res["description"]:
                        st.write(res["description"])
                    if res["why_useful"]:
                        st.markdown(f"**Why it's useful:** {res['why_useful']}")
                    if res["url"]:
                        st.markdown(f"🌐 [Visit Official Site]({res['url']})")
                    else:
                        st.markdown(f"🔍 **Suggested search:** `{res['search_query']}`")

    search_terms = st.session_state.recommended_search_terms
    if search_terms:
        st.markdown("#### Suggested Search Terms for Further Learning")
        with st.container(border=True):
            for term in search_terms:
                st.markdown(f"- `{term}`")
