# Internship Project Report
## AI Study Buddy – An AI-Powered Personalized Learning Assistant

---

### 1. Introduction
Education technology is rapidly evolving with the rise of Generative AI. **AI Study Buddy** is a lightweight, interactive web application designed to act as a personalized academic assistant for students. Built using **Python**, **Streamlit**, and the **Google Gemini API (`google-genai`)**, the application simplifies complex academic concepts, answers student questions conversationally, generates practice quizzes, and recommends curated study resources.

---

### 2. Problem Identification
Students across schools and universities often face three common challenges while studying independently:
1. **One-size-fits-all explanations:** Textbooks and online articles rarely adapt to whether a student is a complete beginner or an advanced learner.
2. **Lack of immediate clarification:** When a student gets stuck on a concept, waiting for office hours or searching through long forums slows down learning.
3. **Time-consuming self-assessment and resource hunting:** Creating practice questions and filtering reliable study materials takes time away from actual learning.

---

### 3. Objectives
- Build an accessible, beginner-friendly Generative AI learning assistant using a clean, modular Python architecture.
- Deliver personalized explanations adapted to **Beginner**, **Intermediate**, and **Advanced** difficulty levels.
- Provide an interactive tutor chatbot that remembers conversation context for follow-up questions.
- Generate validated multiple-choice quizzes with deterministic Python-based scoring and answer explanations.
- Recommend relevant learning resources without fabricating or hallucinating URLs.
- Support **UN Sustainable Development Goal 4 (Quality Education)**.

---

### 4. Proposed Solution
AI Study Buddy solves these challenges through four focused modules unified inside a clean Streamlit dashboard:
1. **AI Learning Chat:** A friendly academic tutor that breaks concepts into small steps, uses everyday analogies, and supports multi-turn follow-up questions.
2. **Topic Simplifier:** A structured explanation generator that outputs six clear sections (Introduction, Simple Explanation, Important Concepts, Real-World Example, Key Points, and Summary) tailored to the student's chosen difficulty.
3. **AI Quiz Generator:** An interactive MCQ generator (1–10 questions) that validates structured JSON, hides answers until submission, calculates scores in Python, and displays explanations.
4. **Learning Resource Recommender:** A categorized recommender covering websites, official documentation, books, video platforms, and search terms.

---

### 5. System Architecture
The application follows a clean, layered architecture:

```text
+---------------------------------------------------+
|        User Interface (Streamlit - app.py)        |
+---------------------------------------------------+
                          |
                          v
+---------------------------------------------------+
|      Feature Modules (modules/*.py)               |
|  chatbot | topic_simplifier | quiz | resources    |
+---------------------------------------------------+
                          |
                          v
+---------------------------------------------------+
|      Prompt Management (utils/prompts.py)         |
+---------------------------------------------------+
                          |
                          v
+---------------------------------------------------+
|      Gemini Client (utils/gemini_client.py)       |
+---------------------------------------------------+
                          |
                          v
+---------------------------------------------------+
|   Google Gemini API (google-genai Python SDK)     |
+---------------------------------------------------+
```

---

### 6. Module Descriptions
- **`app.py`:** Configures the Streamlit page, custom navy/blue educational theme, sidebar navigation (`Home`, `AI Learning Chat`, `Topic Simplifier`, `Quiz Generator`, `Resource Recommender`, `About Project`), and `Clear Session` control.
- **`utils/gemini_client.py`:** Centralizes API key loading from `.streamlit/secrets.toml`, model configuration (`GEMINI_MODEL`), text/chat/JSON generation, and user-friendly error mapping (`GeminiClientError`).
- **`utils/prompts.py`:** Stores the tutor system instruction and structured prompt builders for Topic Simplifier, Quiz Generator, and Resource Recommender.
- **`modules/chatbot.py`:** Manages `st.session_state.chat_messages`, renders chat bubbles, handles empty input, and passes conversation history to Gemini.
- **`modules/topic_simplifier.py`:** Collects topic, optional subject, and difficulty level, and displays the 6-section explanation.
- **`modules/quiz_generator.py`:** Requests structured JSON MCQs, validates question/option/answer schemas (`validate_quiz_data`), computes scores in Python (`calculate_quiz_score`), and supports retaking the quiz.
- **`modules/resource_recommender.py`:** Requests categorized resources and search terms, sanitizes URLs (`_sanitize_url`), and renders resource cards.

---

### 7. Technology Stack
| Component | Technology Used |
| :--- | :--- |
| Programming Language | Python 3.10+ |
| Web Framework / UI | Streamlit |
| AI Model | Google Gemini API (`gemini-3.5-flash-lite`) |
| Official SDK | `google-genai` |
| State & Data Handling | Python dictionaries & Streamlit `session_state` |
| Environment Management | Python Virtual Environment (`.venv`) |
| Version Control | Git & GitHub |

---

### 8. Implementation Details
- **Security:** The Gemini API key is stored exclusively in `.streamlit/secrets.toml`, which is excluded from Git via `.gitignore`.
- **Reliability:** Custom error handling catches missing keys, authentication errors (401/403), rate limits (429), model-not-found errors (404), network failures, and malformed JSON—displaying clear guidance instead of raw stack traces.
- **Deterministic Quiz Scoring:** Gemini generates the questions and answer key in JSON, while Python (`calculate_quiz_score`) evaluates user selections and computes percentages to prevent AI grading errors or duplicate submissions.

---

### 9. Screenshots (Placeholders for Final Submission)
- **[Screenshot 1 Placeholder]:** *Home Dashboard showing welcome banner, four feature cards, and SDG 4 alignment.*
- **[Screenshot 2 Placeholder]:** *AI Learning Chat demonstrating a multi-turn student–tutor conversation.*
- **[Screenshot 3 Placeholder]:** *Topic Simplifier comparing Beginner vs. Advanced explanations.*
- **[Screenshot 4 Placeholder]:** *AI Quiz Generator showing submitted quiz score, percentage, and answer explanations.*
- **[Screenshot 5 Placeholder]:** *Learning Resource Recommender displaying categorized resource cards and search terms.*

---

### 10. Testing and Results
| Test Case | Expected Behavior | Status |
| :--- | :--- | :--- |
| Missing/placeholder API key | Friendly configuration warning; no crash | Verified |
| Empty topic or chat input | Validation warning shown; no API call made | Verified |
| Quiz JSON validation | Rejects malformed items, wrong option counts, or invalid indices | Verified |
| Quiz score calculation | Accurate count and percentage in Python; no duplicate scoring | Verified |
| URL sanitization | Keeps valid top-level/official URLs; strips placeholder/invalid URLs | Verified |
| Streamlit app launch | `streamlit run app.py` starts cleanly without import/runtime errors | Verified |

---

### 11. SDG 4 Contribution
AI Study Buddy aligns with **UN Sustainable Development Goal 4 (Quality Education)**—specifically Target 4.1 and Target 4.4—by lowering barriers to personalized academic support. Students without access to private tutors can use the application to break down complex subjects, test their knowledge, and find reliable study materials at their own pace.

---

### 12. Limitations
- Requires an internet connection and a valid Google Gemini API key.
- Data is stored in-memory within Streamlit's session state (no persistent database).
- Responses depend on Gemini API availability and rate limits.

---

### 13. Future Scope
- Exporting simplified notes and quiz results as downloadable Markdown or PDF files.
- Flashcard generation for active-recall revision.
- Multi-language support for non-native English learners.
- Session-level study progress summaries.

---

### 14. Conclusion
AI Study Buddy demonstrates how Generative AI can be applied responsibly and effectively to solve a real-world educational challenge. With a clean modular architecture, reliable `google-genai` integration, deterministic quiz evaluation, and an intuitive Streamlit interface, the project fulfills all functional, technical, and SDG 4 objectives for an internship capstone.
