"""Module 3: AI Quiz Generator — interactive MCQs with Python-based scoring and explanations."""

from __future__ import annotations

from typing import Any

import streamlit as st

from utils.gemini_client import GeminiClientError, generate_json
from utils.prompts import build_quiz_prompt

DIFFICULTY_LEVELS = ["Beginner", "Intermediate", "Advanced"]


def validate_quiz_data(data: Any) -> list[dict[str, Any]]:
    """Validate and normalize structured quiz JSON returned by Gemini."""
    raw_questions = data.get("questions") if isinstance(data, dict) else data
    if not isinstance(raw_questions, list) or not raw_questions:
        raise GeminiClientError(
            "The generated quiz did not contain valid questions. Please try again."
        )

    validated: list[dict[str, Any]] = []
    for item in raw_questions:
        if not isinstance(item, dict):
            raise GeminiClientError("Quiz format was invalid. Please generate the quiz again.")

        question = str(item.get("question", "")).strip()
        options = item.get("options")
        correct_index = item.get("correct_index")
        explanation = str(item.get("explanation", "")).strip()

        if not question:
            raise GeminiClientError("A generated question was empty. Please try again.")
        if not isinstance(options, list) or len(options) != 4:
            raise GeminiClientError("Each question must have exactly 4 options. Please try again.")

        cleaned_options = [str(opt).strip() for opt in options]
        if any(not opt for opt in cleaned_options):
            raise GeminiClientError("One of the answer options was empty. Please try again.")

        if isinstance(correct_index, bool) or not isinstance(correct_index, int) or not (0 <= correct_index <= 3):
            raise GeminiClientError("Quiz answer key was invalid. Please generate the quiz again.")

        if not explanation:
            explanation = f"The correct answer is: {cleaned_options[correct_index]}."

        validated.append(
            {
                "question": question,
                "options": cleaned_options,
                "correct_index": correct_index,
                "explanation": explanation,
            }
        )

    return validated


def calculate_quiz_score(
    questions: list[dict[str, Any]],
    user_answers: dict[int, int | None],
) -> dict[str, Any]:
    """Calculate quiz score and per-question breakdown using pure Python logic."""
    total = len(questions)
    correct_count = 0
    breakdown: list[dict[str, Any]] = []

    for idx, q in enumerate(questions):
        selected = user_answers.get(idx)
        correct_idx = q["correct_index"]
        is_correct = selected is not None and selected == correct_idx
        if is_correct:
            correct_count += 1
        breakdown.append(
            {
                "index": idx,
                "selected_index": selected,
                "correct_index": correct_idx,
                "is_correct": is_correct,
            }
        )

    percentage = round((correct_count / total) * 100, 1) if total > 0 else 0.0
    return {
        "correct_count": correct_count,
        "total": total,
        "percentage": percentage,
        "breakdown": breakdown,
    }


def _init_quiz_state() -> None:
    """Initialize quiz session state variables."""
    defaults: dict[str, Any] = {
        "quiz_questions": None,
        "quiz_meta": None,
        "quiz_submitted": False,
        "quiz_result": None,
        "quiz_attempt_id": 0,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def _reset_attempt_widgets(num_questions: int, attempt_id: int) -> None:
    """Clear radio widget selections for a fresh attempt."""
    for idx in range(num_questions):
        widget_key = f"quiz_q_{attempt_id}_{idx}"
        if widget_key in st.session_state:
            del st.session_state[widget_key]


def render_quiz_generator() -> None:
    """Render the AI Quiz Generator page."""
    _init_quiz_state()

    st.subheader("📝 AI Quiz Generator")
    st.caption(
        "Test your understanding with automatically generated multiple-choice questions, "
        "instant Python-verified scoring, and clear answer explanations."
    )

    with st.form("quiz_generator_form"):
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            topic = st.text_input(
                "Topic Name *",
                placeholder="e.g., Python Loops, Photosynthesis, World War II",
            )
        with col2:
            difficulty = st.selectbox("Difficulty Level", options=DIFFICULTY_LEVELS)
        with col3:
            num_questions = st.number_input(
                "Questions",
                min_value=1,
                max_value=10,
                value=5,
                step=1,
            )

        generate_btn = st.form_submit_button("Generate Quiz", type="primary", use_container_width=True)

    if generate_btn:
        if not topic.strip():
            st.warning("Please enter a topic name to generate a quiz.")
        else:
            prompt = build_quiz_prompt(
                topic=topic,
                difficulty=difficulty,
                num_questions=int(num_questions),
            )
            with st.spinner(f"Generating {int(num_questions)} {difficulty.lower()} questions on '{topic.strip()}'..."):
                try:
                    raw_data = generate_json(prompt, temperature=0.4)
                    questions = validate_quiz_data(raw_data)
                    st.session_state.quiz_questions = questions
                    st.session_state.quiz_meta = {
                        "topic": topic.strip(),
                        "difficulty": difficulty,
                    }
                    st.session_state.quiz_submitted = False
                    st.session_state.quiz_result = None
                    st.session_state.quiz_attempt_id += 1
                except GeminiClientError as err:
                    st.error(str(err))

    questions = st.session_state.quiz_questions
    if not questions:
        return

    meta = st.session_state.quiz_meta or {}
    attempt_id = st.session_state.quiz_attempt_id

    st.divider()
    st.markdown(
        f"### Quiz: {meta.get('topic', '')} "
        f"({meta.get('difficulty', '')} • {len(questions)} Questions)"
    )

    # Display questions with selectable radio options
    user_answers: dict[int, int | None] = {}
    for idx, q in enumerate(questions):
        with st.container(border=True):
            st.markdown(f"**Q{idx + 1}. {q['question']}**")
            option_indices = list(range(4))
            selected_idx = st.radio(
                label=f"Select an answer for Question {idx + 1}",
                options=option_indices,
                format_func=lambda i, opts=q["options"]: opts[i],
                index=None,
                key=f"quiz_q_{attempt_id}_{idx}",
                disabled=st.session_state.quiz_submitted,
                label_visibility="collapsed",
            )
            user_answers[idx] = selected_idx

            # Show feedback and explanation ONLY after submission
            if st.session_state.quiz_submitted and st.session_state.quiz_result:
                item = st.session_state.quiz_result["breakdown"][idx]
                correct_text = q["options"][item["correct_index"]]
                if item["is_correct"]:
                    st.success(f"Correct! — {q['explanation']}")
                else:
                    if item["selected_index"] is None:
                        st.error(f"Not answered. Correct answer: **{correct_text}**")
                    else:
                        chosen_text = q["options"][item["selected_index"]]
                        st.error(
                            f"Incorrect (you chose: *{chosen_text}*). "
                            f"Correct answer: **{correct_text}**"
                        )
                    st.info(f"Explanation: {q['explanation']}")

    # Submit or Retake controls
    if not st.session_state.quiz_submitted:
        if st.button("Submit Quiz", type="primary", use_container_width=True):
            unanswered = [i + 1 for i, ans in user_answers.items() if ans is None]
            if unanswered:
                st.warning(
                    f"Please answer all questions before submitting "
                    f"(unanswered: {', '.join(map(str, unanswered))})."
                )
            else:
                st.session_state.quiz_result = calculate_quiz_score(questions, user_answers)
                st.session_state.quiz_submitted = True
                st.rerun()
    else:
        result = st.session_state.quiz_result
        if result:
            score_col1, score_col2 = st.columns(2)
            with score_col1:
                st.metric("Final Score", f"{result['correct_count']} / {result['total']}")
            with score_col2:
                st.metric("Percentage", f"{result['percentage']}%")

            if result["percentage"] >= 80:
                st.success("Great job! You have a strong grasp of this topic.")
            elif result["percentage"] >= 50:
                st.info("Good effort! Review the explanations above to strengthen any gaps.")
            else:
                st.warning("Keep practicing! Review the explanations and try retaking the quiz.")

        if st.button("Retake Quiz", type="primary", use_container_width=True):
            _reset_attempt_widgets(len(questions), attempt_id)
            st.session_state.quiz_submitted = False
            st.session_state.quiz_result = None
            st.session_state.quiz_attempt_id += 1
            st.rerun()
