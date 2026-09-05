"""
Generate personalized appreciation text using Ollama (Mistral, offline).
Falls back to template-based generation if Ollama is not running.
"""
import requests
from pep_certificate.config import OLLAMA_URL, OLLAMA_MODEL

# ── Template fallback ──────────────────────────────────────────────────────────

TRAIT_SENTENCES = {
    "active":       "Demonstrated active and enthusiastic participation in every session of the program",
    "enthusiast":   "Showed remarkable enthusiasm and curiosity while exploring AI/ML concepts",
    "hardwork":     "Displayed commendable hardwork and dedication towards mastering new skills",
    "excel":        "Excelled in understanding and applying advanced AI/ML methodologies",
    "interest":     "Showed genuine interest and strong motivation in the field of Artificial Intelligence",
    "team":         "Demonstrated excellent collaborative spirit and effective teamwork skills",
    "question":     "Engaged actively through insightful questions and intellectual curiosity",
    "learn":        "Consistently demonstrated a strong drive to learn and grow throughout the program",
    "attend":       "Maintained sincere and consistent presence across all program sessions",
    "good":         "Exhibited consistent engagement and a positive learning attitude throughout",
    "great":        "Showcased commendable performance and a growth-oriented mindset",
    "creative":     "Brought creative thinking and innovative ideas to the learning experience",
    "understand":   "Displayed a strong grasp of AI/ML concepts with clarity and precision",
    "practical":    "Applied theoretical knowledge effectively in hands-on practical sessions",
}

SECOND_LINE = (
    "Showed a strong willingness to grow and apply concepts in the field of "
    "Artificial Intelligence and Machine Learning"
)

DEFAULT_LINES = [
    "Demonstrated sincere commitment and active engagement throughout the AI/ML PEP program",
    SECOND_LINE,
]


def _template_fallback(feedback: str, cert_type: str) -> str:
    feedback_lower = feedback.lower()
    matched = []
    for keyword, sentence in TRAIT_SENTENCES.items():
        if keyword in feedback_lower:
            matched.append(sentence)
        if len(matched) == 2:
            break

    if not matched:
        matched = DEFAULT_LINES[:]
    elif len(matched) == 1:
        matched.append(SECOND_LINE)

    return "\n".join(matched)


# ── Ollama / Mistral ───────────────────────────────────────────────────────────

def _call_ollama(mentor_feedback: str, student_input: str, cert_type: str) -> str:
    prompt = (
        f"You are writing appreciation sentences for a student certificate.\n\n"
        f"Certificate Type: {cert_type}\n"
        f"Mentor Feedback: \"{mentor_feedback}\"\n"
        f"Student said they enjoyed: \"{student_input}\"\n\n"
        f"Write EXACTLY 2 formal appreciation sentences that:\n"
        f"1. Highlight the student's specific positive trait from the feedback\n"
        f"2. Reference their AI/ML learning journey\n"
        f"3. Sound warm, human-written, and concise (max 25 words each)\n\n"
        f"Output ONLY the 2 sentences separated by a newline. No numbering, no extra text."
    )

    response = requests.post(
        OLLAMA_URL,
        json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
        timeout=45,
    )
    response.raise_for_status()
    result = response.json().get("response", "").strip()

    # Ensure we got at least 2 lines
    lines = [l.strip() for l in result.split("\n") if l.strip()]
    if len(lines) < 2:
        lines.append(SECOND_LINE)
    return "\n".join(lines[:2])


# ── Public API ─────────────────────────────────────────────────────────────────

def generate_appreciation_text(student: dict) -> str:
    """
    Generate 2-line personalized certificate text for a student.
    Uses Ollama/Mistral if available, otherwise template fallback.
    """
    mentor_feedback = str(student.get("mentor_feedback", "")).strip()
    student_input   = str(student.get("student_input", "")).strip()
    cert_type       = str(student.get("cert_type", "Completion")).strip()

    try:
        print("   🤖 Calling Ollama/Mistral...")
        text = _call_ollama(mentor_feedback, student_input, cert_type)
        print("   ✅ Ollama responded")
        return text
    except Exception as e:
        print(f"   ⚠️  Ollama unavailable ({e}). Using template fallback.")
        return _template_fallback(mentor_feedback, cert_type)
