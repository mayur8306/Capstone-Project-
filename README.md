# AI Study Buddy – An AI-Powered Personalized Learning Assistant

## 1. Project Overview
**AI Study Buddy** is a beginner-friendly Generative AI web application built with **Python**, **Streamlit**, and the **Google Gemini API (`google-genai`)**. It helps students understand difficult academic topics through interactive tutoring, difficulty-tailored explanations, practice quizzes, and curated learning resources.

## 2. Problem Statement
Students frequently struggle to understand complex academic concepts because traditional textbooks and generic online articles may not match their current learning level. Finding clear explanations, relevant practice questions, and trustworthy study materials also consumes valuable study time.

## 3. Proposed Solution
AI Study Buddy acts as an on-demand, personalized academic companion that:
- Answers questions conversationally like a friendly tutor while remembering context.
- Breaks down difficult topics into structured explanations tailored to **Beginner**, **Intermediate**, or **Advanced** levels.
- Generates interactive multiple-choice quizzes with Python-verified scoring and explanations.
- Recommends learning websites, documentation, books, video platforms, and search terms without inventing fake URLs.

## 4. SDG 4 Alignment
This project directly supports **United Nations Sustainable Development Goal 4 (SDG 4 – Quality Education)** by promoting accessible, inclusive, and personalized learning experiences for students regardless of their background or pace.

## 5. Features and Functionality
1. **AI Learning Chat (`modules/chatbot.py`)**
   - Conversational tutor using Gemini with session-state memory for follow-up questions.
   - Explains concepts in simple language with everyday examples.
   - Includes a **Clear Chat** button, loading indicator, and empty-input/error handling.
2. **Topic Simplifier (`modules/topic_simplifier.py`)**
   - Accepts topic name, optional subject, and difficulty level (`Beginner`, `Intermediate`, `Advanced`).
   - Returns a 6-part structured breakdown: Topic Introduction, Simple Explanation, Important Concepts, Real-World Example, Key Points to Remember, and Short Summary.
3. **AI Quiz Generator (`modules/quiz_generator.py`)**
   - Generates 1 to 10 multiple-choice questions (default: 5) with 4 options each.
   - Validates structured JSON before rendering; hides correct answers until submission.
   - Computes final score and percentage using pure Python logic, prevents duplicate scoring, displays explanations, and supports **Retake Quiz**.
4. **Learning Resource Recommender (`modules/resource_recommender.py`)**
   - Recommends learning websites, official documentation, books/study materials, video platforms, and suggested search terms.
   - Sanitizes URLs so only reliable domains are linked; otherwise displays the resource name and a suggested search query.

## 6. Technology Stack
- **Programming Language:** Python 3.10+
- **Frontend:** Streamlit
- **AI Model:** Google Gemini API (`gemini-3.5-flash-lite` configurable via `.env` / secrets)
- **Gemini SDK:** `google-genai`
- **Data & State Handling:** Python dictionaries & Streamlit Session State
- **Environment:** Python Virtual Environment (`.venv`)
- **Version Control:** Git & GitHub

## 7. System Architecture
```text
User Interface (Streamlit - app.py)
        │
        ▼
Feature Modules (modules/*.py)
        │
        ▼
Prompt Management (utils/prompts.py)
        │
        ▼
Gemini Client (utils/gemini_client.py)
        │
        ▼
Google Gemini API (google-genai SDK)
        │
        ▼
Validated Response ──► Streamlit Interface
```

## 8. Folder Structure
```text
AI-Study-Buddy/
├── app.py
├── modules/
│   ├── __init__.py
│   ├── chatbot.py
│   ├── topic_simplifier.py
│   ├── quiz_generator.py
│   └── resource_recommender.py
├── utils/
│   ├── __init__.py
│   ├── gemini_client.py
│   └── prompts.py
├── .streamlit/
│   ├── config.toml
│   └── secrets.toml          # Excluded from Git
├── requirements.txt
├── .gitignore
├── README.md
└── PROJECT_REPORT.md
```

## 9. Installation Instructions
1. **Clone or open the repository:**
   ```bash
   git clone <your-repo-url>
   cd "AI Study Buddy"
   ```
2. **Create and activate a virtual environment:**
   - **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## 10. Gemini API Configuration
Open `.streamlit/secrets.toml` and replace `"YOUR_API_KEY"` with your Google AI Studio Gemini API key:
```toml
GEMINI_API_KEY = "your-actual-gemini-api-key"
GEMINI_MODEL = "gemini-3.5-flash-lite"
```
> **Security Note:** `.streamlit/secrets.toml` is listed in `.gitignore` so your API key is never committed to GitHub.

## 11. How to Run the Project
From the project root directory (with your virtual environment activated):
```bash
streamlit run app.py
```
Then open the local URL printed in the terminal (usually `http://localhost:8501`).

## 12. Testing Details
- Verified Python syntax compilation and module imports across all files.
- Verified quiz JSON validation, score calculation (`calculate_quiz_score`), and URL sanitization (`_sanitize_url`) via automated unit tests.
- Verified missing API key detection, empty input validation, and graceful error mapping (`GeminiClientError`) without exposing raw stack traces.
- Verified Streamlit application startup (`streamlit run app.py`).

## 13. Limitations
- Requires an active internet connection and a valid Gemini API key.
- Conversation history and quiz results are stored in Streamlit session state and reset when the browser tab is closed or the session is cleared.
- Subject to Google Gemini API rate limits and free-tier quotas.

## 14. Future Enhancements
- Exportable study notes and quiz review sheets (Markdown/PDF).
- Flashcard mode for spaced-repetition revision.
- Multi-language explanations for regional and international students.
