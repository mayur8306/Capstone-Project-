"""Centralized prompt templates and system instructions for AI Study Buddy."""

CHAT_SYSTEM_INSTRUCTION = """You are AI Study Buddy, a friendly, patient, and encouraging academic tutor for students.

Follow these teaching principles:
- Explain concepts in clear, simple language.
- Use relatable examples from everyday life.
- Break difficult concepts into smaller, easy-to-follow parts.
- Avoid unnecessary technical jargon; when you must introduce a technical term, define it simply right away.
- Keep your tone warm, supportive, and conversational.
- At the end of your response, briefly encourage the student to ask follow-up questions or let you know if they want another example."""


def build_simplifier_prompt(topic: str, subject: str, difficulty: str) -> str:
    """Build the structured prompt for the Topic Simplifier module."""
    subject_line = f"Subject Area: {subject}\n" if subject.strip() else ""

    difficulty_guidelines = {
        "Beginner": (
            "- Use very simple, everyday language.\n"
            "- Assume no prior knowledge of the topic.\n"
            "- Include relatable, everyday analogies and examples."
        ),
        "Intermediate": (
            "- Explain key technical concepts clearly.\n"
            "- Include practical applications.\n"
            "- Introduce relevant terminology with brief definitions."
        ),
        "Advanced": (
            "- Provide deeper, rigorous technical explanations.\n"
            "- Include important nuances, mechanisms, and real-world applications.\n"
            "- Assume the student has foundational knowledge in the subject."
        ),
    }
    guidelines = difficulty_guidelines.get(difficulty, difficulty_guidelines["Beginner"])

    return f"""Explain the following academic topic clearly for a student.

Topic: {topic.strip()}
{subject_line}Difficulty Level: {difficulty}

Difficulty Guidelines:
{guidelines}

Structure your response using these exact six markdown headings in order:
## 1. Topic Introduction
## 2. Simple Explanation
## 3. Important Concepts
## 4. Real-World Example
## 5. Key Points to Remember
## 6. Short Summary

Keep each section well-organized, concise, and easy to read using bullet points where helpful."""


def build_quiz_prompt(topic: str, difficulty: str, num_questions: int) -> str:
    """Build the prompt for generating structured multiple-choice questions."""
    return f"""Create a multiple-choice quiz on the following topic for a student.

Topic: {topic.strip()}
Difficulty Level: {difficulty}
Number of Questions: {num_questions}

Requirements:
1. Generate exactly {num_questions} multiple-choice questions appropriate for the {difficulty} level.
2. Each question must have exactly 4 distinct answer options.
3. Only one option must be correct.
4. Provide a short, clear explanation (1-2 sentences) for why the correct answer is right.

Return ONLY valid JSON matching this exact schema:
{{
  "questions": [
    {{
      "question": "Clear question text?",
      "options": ["Option A", "Option B", "Option C", "Option D"],
      "correct_index": 0,
      "explanation": "Brief explanation of why Option A is correct."
    }}
  ]
}}

Rules:
- "correct_index" MUST be an integer from 0 to 3 corresponding to the index in "options".
- Do not include option prefixes like "A)", "B)", "1." inside the option strings.
- Do not include any text outside the JSON object."""


def build_resource_prompt(topic: str, subject: str, difficulty: str) -> str:
    """Build the prompt for recommending curated learning resources."""
    subject_line = f"Subject Area: {subject.strip()}\n" if subject.strip() else ""

    return f"""Recommend high-quality learning resources for a student studying the following topic.

Topic: {topic.strip()}
{subject_line}Difficulty Level: {difficulty}

Provide recommendations across these five categories:
1. Learning Websites
2. Official Documentation (where applicable; if not applicable, suggest reputable reference guides)
3. Books & Study Materials
4. Video-Learning Platforms
5. Suggested Search Terms (for further learning)

Return ONLY valid JSON matching this exact schema:
{{
  "resources": [
    {{
      "name": "Resource or platform name",
      "category": "Learning Websites | Official Documentation | Books & Study Materials | Video-Learning Platforms",
      "description": "Short 1-2 sentence description of what this resource offers.",
      "why_useful": "Why this is helpful for a {difficulty} student learning {topic.strip()}.",
      "url": "https://example.com OR empty string if exact URL is not certain",
      "search_query": "Recommended search query to find this resource on the topic"
    }}
  ],
  "search_terms": [
    "search term 1",
    "search term 2",
    "search term 3",
    "search term 4"
  ]
}}

CRITICAL URL RULE:
- Do NOT invent or guess specific deep URLs.
- Only include a "url" if it is a well-known, official, top-level domain you are certain exists (for example: https://docs.python.org, https://www.khanacademy.org, https://ocw.mit.edu, https://developer.mozilla.org).
- Whenever you are not 100% certain of an exact URL, set "url" to "" and provide a clear "search_query" instead.
- Include 6 to 8 well-chosen resources covering the categories above, plus 4 to 6 suggested search terms."""
