"""Central configuration for the PEP Certificate Pipeline."""
import os
from pathlib import Path

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).parent.parent
CREDENTIALS_PATH = BASE_DIR / "credentials.json"
OUTPUT_DIR = Path(__file__).parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)
VERIFICATION_FILE = Path(__file__).parent / "verification.json"

# ── Google Sheet ───────────────────────────────────────────────────────────────
SHEET_ID = "1maOFSBgeSNOMOA30XJxKKXrCUezDCUzqjSpkGCRXJNc"

# Google API scopes needed for read + write
GOOGLE_SCOPES = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

# ── Program Info ───────────────────────────────────────────────────────────────
PROGRAM_NAME = "AI/ML Placement Empowerment Program 2026"
PROGRAM_SHORT = "AI/ML PEP 2026"
ISSUING_INSTITUTION = "Placement Empowerment Program"

# ── Ollama / LLM ───────────────────────────────────────────────────────────────
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "mistral"

# ── Verification URL ───────────────────────────────────────────────────────────
VERIFY_BASE_URL = "https://AFSAL-AHMED.github.io/pep-verify/"

# ── Column mapping: Sheet header → Python key ──────────────────────────────────
COLUMN_MAP = {
    "Timestamp":                               "timestamp",
    "Full Name":                               "name",
    "EmailId":                                 "email",
    "Register no":                             "reg_no",
    "Department":                              "dept",
    "WhatsApp Number":                         "whatsapp",
    "LinkedIn Profile URL":                    "linkedin",
    "What did you enjoy most in the program?": "student_input",
    "MAM FEEDBACK":                            "mentor_feedback",
    "CERTIFICATE TYPE":                        "cert_type",
    "CERT_ID":                                 "cert_id",
    "STATUS":                                  "status",
}

# ── Certificate Themes ─────────────────────────────────────────────────────────
CERT_THEMES = {
    "Completion": {
        "primary":   "#5B6474",
        "secondary": "#F8F9FA",
        "accent":    "#8D9AAD",
        "label":     "CERTIFICATE OF COMPLETION",
    },
    "Appreciation": {
        "primary":   "#C9A84C",
        "secondary": "#FFFDF0",
        "accent":    "#A07C28",
        "label":     "CERTIFICATE OF APPRECIATION",
    },
    "Active Participation": {
        "primary":   "#1A6DB5",
        "secondary": "#F0F7FF",
        "accent":    "#0F4D8A",
        "label":     "CERTIFICATE OF ACTIVE PARTICIPATION",
    },
    "Excellence": {
        "primary":   "#7C5A1E",
        "secondary": "#FFFBF0",
        "accent":    "#5A3E0A",
        "label":     "CERTIFICATE OF EXCELLENCE",
    },
}
