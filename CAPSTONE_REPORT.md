> **Details to Fill In Before Exporting to PDF**
> - Replace `[My Full Name]` with your full name (in the header and PDF filename).
> - Replace `https://github.com/<username>/<repo>` in **Section 7** with your live GitHub repository URL.
> - Take the 6 screenshots listed in **Section 6** from the running app and insert them above their respective captions.
> - Export to PDF using the required filename convention: `SDG4_AIStudyBuddy_<MyName>.pdf`.

---

# AI Study Buddy — An AI-Powered Personalized Learning Assistant

**Submitted by:** [My Full Name]  
**Program:** Lenovo LEAP NextGen Scholar Program (Artificial Intelligence)  
**SDG Alignment:** UN SDG 4 — Quality Education  

---

## 1. Selected SDG and Reason for Selection

**Selected SDG:** United Nations Sustainable Development Goal 4 (**SDG 4 — Quality Education**), which aims to ensure inclusive and equitable quality education and promote lifelong learning opportunities for all.

**Why It Matters:** Access to personalized academic support remains uneven. While some students can afford private tutors or specialized coaching, many learners rely solely on static textbooks or generic online articles that do not adapt to their current knowledge level. Leveraging Generative AI to provide free, on-demand, level-appropriate tutoring, concept simplification, self-assessment, and resource discovery helps bridge this gap and makes self-paced learning more inclusive.

---

## 2. Problem Statement

- **What is the problem?** Students frequently struggle to understand complex academic concepts because traditional learning materials present explanations at a single fixed difficulty level and do not support interactive follow-up questioning.
- **Where does it exist?** Across schools, colleges, and self-study environments where student-to-teacher ratios are high and personalized one-on-one academic guidance is limited outside classroom hours.
- **Who is affected?** School and university students—especially beginners encountering unfamiliar technical subjects and self-learners without access to private tutoring.
- **Why is it serious?** When foundational concepts remain unclear, students lose confidence, spend excessive time searching for understandable explanations and practice questions, and fall behind in cumulative coursework.
- **What happens if it is not solved?** Learning gaps widen over time, exam preparation becomes rote memorization rather than conceptual understanding, and unequal access to personalized academic help persists.

---

## 3. Proposed Solution

**AI Study Buddy** is a lightweight, modular Generative AI web application built with **Python**, **Streamlit**, and the **Google Gemini API (`google-genai`)** that acts as an interactive, level-aware study companion.

### Step-by-Step System Workflow
1. **User Interface (`app.py`):** A clean Streamlit dashboard lets the student select a learning tool from the sidebar or home cards (`AI Learning Chat`, `Topic Simplifier`, `Quiz Generator`, `Resource Recommender`) and manage session state (`Clear Session`).
2. **Prompt Management (`utils/prompts.py`):** Each module builds a structured prompt or system instruction tailored to the student's topic, optional subject, and chosen difficulty (`Beginner`, `Intermediate`, or `Advanced`).
3. **Centralized AI Client (`utils/gemini_client.py`):** Reads `GEMINI_API_KEY` and `GEMINI_MODEL` (`gemini-3.5-flash-lite`) from `.env` (with fallback to environment variables and `.streamlit/secrets.toml`) and calls the official `google-genai` SDK (`generate_chat_response`, `generate_text`, `generate_json`).
4. **Guardrails & Validation:**
   - **API & Input Guardrails:** Detects missing/placeholder API keys (`is_api_configured()`), rejects empty inputs before making API calls, and maps 401/403 authentication errors, 429 quota/rate limits, 404 model errors, and network failures into student-friendly `GeminiClientError` messages without exposing raw stack traces.
   - **Deterministic Quiz Scoring (`modules/quiz_generator.py`):** Validates AI-generated JSON (`validate_quiz_data` enforces 4 non-empty options, integer `correct_index` in `0..3`, and an explanation), hides answers until submission, prevents duplicate scoring, and computes scores using pure Python (`calculate_quiz_score`).
   - **URL Sanitization (`modules/resource_recommender.py`):** Strips unverified or placeholder URLs via `_sanitize_url` and falls back to copyable search queries so students are not sent to broken or invented links.
5. **State Management & Fallback Behavior:** No external database is used; conversation history, simplified explanations, quiz attempts, and recommendations are stored in Python dictionaries and `st.session_state`. If the API key is missing or Gemini is unreachable, the app remains navigable and displays clear guidance instead of crashing.

**Target Users:** High school and college students, self-learners, and peers preparing for coursework or technical interviews.

---

## 4. Project Features

1. **Home Dashboard & Navigation (`app.py`):** Provides a welcome overview, four clickable feature cards that navigate directly to each tool, a 3-step *How It Works* guide, UN SDG 4 alignment banner, sidebar navigation, and a `Clear Session` reset button.
2. **AI Learning Chat (`modules/chatbot.py`):** An interactive academic tutor that explains concepts in simple everyday language, maintains multi-turn conversation history in `st.session_state.chat_messages` for follow-up questions, and includes a `Clear Chat` button.
3. **Topic Simplifier (`modules/topic_simplifier.py`):** Accepts a topic name, optional subject, and difficulty (`Beginner`, `Intermediate`, `Advanced`) and generates a structured 6-part breakdown: *Topic Introduction*, *Simple Explanation*, *Important Concepts*, *Real-World Example*, *Key Points to Remember*, and *Short Summary*.
4. **AI Quiz Generator (`modules/quiz_generator.py`):** Generates 1–10 multiple-choice questions (default 5) in validated JSON, conceals correct answers until submission, evaluates answers using pure Python logic, displays score/percentage and per-question explanations, and supports `Retake Quiz`.
5. **Learning Resource Recommender (`modules/resource_recommender.py`):** Recommends categorized study materials (*Learning Websites*, *Official Documentation*, *Books & Study Materials*, *Video-Learning Platforms*) with descriptions, usefulness rationale, sanitized links or search queries, and *Suggested Search Terms*.
6. **About Project (`app.py`):** Summarizes the problem statement, proposed solution, technology stack, SDG 4 alignment, core features, and future scope inside the app.

---

## 5. Technology Stack

- **Programming Language:** Python `3.10.11` (virtual environment `.venv`)
- **Web / UI Framework:** Streamlit (`streamlit>=1.38.0`; verified on `1.65.0`)
- **AI Model & SDK:** Google Gemini API (`gemini-3.5-flash-lite`) via the official `google-genai` Python SDK (`google-genai>=1.0.0`; verified on `2.33.0`)
- **Data & State Handling:** Python dictionaries and Streamlit `st.session_state` (no external database)
- **Configuration & Secrets:** `.env` and `.streamlit/secrets.toml` (both excluded via `.gitignore`), `.streamlit/config.toml`

### Verified Testing & Live Execution Results
- **Syntax & Import Verification:** `py_compile` passed with zero errors across `app.py`, `utils/gemini_client.py`, `utils/prompts.py`, and all four `modules/*.py` files.
- **Automated Unit & Guardrail Checks:** Passed (`ALL_UNIT_CHECKS_PASSED`), verifying missing API key detection, empty input rejection, `ConnectionError` mapping, JSON fence stripping, Beginner vs. Advanced prompt differentiation, quiz schema validation, Python score calculation (`50.0%` on 1/2), and URL sanitization.
- **Server Startup Check:** `streamlit run app.py --server.headless true --server.port 8501` returned `HTTP_STATUS:200`.
- **Live Gemini API End-to-End Check (`gemini-3.5-flash-lite`):** All four modules succeeded against the live API (`1_CHAT_OK`: 427 chars; `2_SIMPLIFIER_OK`: 3,033 chars; `3_QUIZ_OK`: 3 validated MCQs; `4_RESOURCES_OK`: 6 resources and 5 search terms).

### Key Tracked Repository Paths
- `app.py`
- `modules/chatbot.py`, `modules/topic_simplifier.py`, `modules/quiz_generator.py`, `modules/resource_recommender.py`
- `utils/gemini_client.py`, `utils/prompts.py`
- `.streamlit/config.toml`, `requirements.txt`, `.gitignore`, `README.md`, `PROJECT_REPORT.md`, `CAPSTONE_REPORT.md`

---

## 6. Project Screenshots (Proof of Work)

1. **Home Dashboard** (`Home` page)  
   *Figure 1: AI Study Buddy Home Dashboard displaying the welcome banner, four interactive feature cards, workflow overview, and UN SDG 4 alignment.*

2. **AI Learning Chat** (`AI Learning Chat` page)  
   *Figure 2: Multi-turn conversation in AI Learning Chat demonstrating a beginner-friendly explanation and contextual follow-up response.*

3. **Topic Simplifier — Beginner Level** (`Topic Simplifier` page)  
   *Figure 3: Six-section structured explanation generated at the Beginner difficulty level with everyday analogies.*

4. **Topic Simplifier — Advanced Level** (`Topic Simplifier` page)  
   *Figure 4: Technical explanation for the same topic at the Advanced difficulty level showing adapted depth and terminology.*

5. **AI Quiz Generator — Submitted Results** (`Quiz Generator` page)  
   *Figure 5: Submitted 5-question multiple-choice quiz displaying the Python-calculated final score, percentage, and per-question answer explanations.*

6. **Learning Resource Recommender** (`Resource Recommender` page)  
   *Figure 6: Categorized study resource cards with descriptions, usefulness notes, safe search queries, and suggested search terms.*

---

## 7. Open Source Repository

- **GitHub Repository URL:** `https://github.com/mayur8306/Capstone-Project-`
- **Repository Contents:**
  - Application entry point (`app.py`) and modular feature pages (`modules/`)
  - Centralized Gemini API client and prompt templates (`utils/`)
  - Dependency manifest (`requirements.txt`) and Streamlit theme config (`.streamlit/config.toml`)
  - Security exclusions (`.gitignore` protecting `.env`, `.streamlit/secrets.toml`, and `.venv/`)
  - Documentation (`README.md`, `PROJECT_REPORT.md`, and `CAPSTONE_REPORT.md`)

---

## 8. Future Scope

1. **Downloadable Study Notes & Quiz Exports:** Allow students to export simplified topic breakdowns and completed quiz reviews as Markdown or PDF files for offline revision.
2. **Multilingual Learning Support:** Add a language selector so students can receive explanations and quizzes in regional languages while keeping technical terms clear.
3. **Flashcard & Active-Recall Mode:** Convert simplified topic key points into interactive flip-style flashcards for quick exam preparation.
4. **Session Study Progress Summary:** Track topics covered and quiz scores across a study session so learners can identify weak areas before clearing or ending their session.
