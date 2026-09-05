#!/usr/bin/env python3
"""
Main PEP Certificate Pipeline.

Usage:
  python -m pep_certificate.cert_pipeline            # process all ready students
  python -m pep_certificate.cert_pipeline --dry-run  # preview without generating
"""
import sys
import os
import json
import argparse
import hashlib
import uuid
from datetime import datetime
from pathlib import Path

# Ensure parent package is importable
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pep_certificate.config import VERIFICATION_FILE
from pep_certificate.sheet_reader import get_ready_students, write_back_status
from pep_certificate.text_generator import generate_appreciation_text
from pep_certificate.cert_builder import build_certificate
from pep_certificate.email_cert import send_certificate_email


# ── Helpers ────────────────────────────────────────────────────────────────────

def _generate_cert_id(student: dict) -> str:
    """
    Generate a unique, professional certificate ID.

    Format: AIML-PEP-{YEAR}-{DEPT3}-{HASH6}
    Example: AIML-PEP-2026-CSE-A4F8B2

    - DEPT3   : First 3 letters of dept, uppercase (e.g. CSE, ECE, IT)
    - HASH6   : First 6 hex chars of SHA-256(name + reg_no + uuid4)
                Guarantees uniqueness even if name/reg_no repeat.
    """
    year  = datetime.now().year

    # Department code — strip only articles/prepositions, keep subject words
    dept_raw = student.get("dept", "GEN")
    stop = {"of", "and", "in", "the", "&", "-", "department", "dept"}
    words = [w for w in dept_raw.split() if w.lower() not in stop]

    if len(words) >= 3:
        dept_code = "".join(w[0] for w in words[:3]).upper()   # CSE, ECE, MCA
    elif len(words) == 2:
        dept_code = "".join(w[0] for w in words).upper()       # IT, ME, CE
    elif words:
        dept_code = words[0][:3].upper()                        # COM, PHY
    else:
        dept_code = "GEN"


    # Unique hash — SHA256 of name + reg + fresh UUID (never collides)
    seed  = f"{student.get('name','')}{student.get('reg_no','')}{uuid.uuid4()}"
    h6    = hashlib.sha256(seed.encode()).hexdigest()[:6].upper()

    return f"AIML-PEP-{year}-{dept_code}-{h6}"


def _load_verification() -> dict:
    if VERIFICATION_FILE.exists():
        with open(VERIFICATION_FILE, "r") as f:
            return json.load(f)
    return {}


def _save_verification(data: dict):
    with open(VERIFICATION_FILE, "w") as f:
        json.dump(data, f, indent=2)


# ── Per-student processing ─────────────────────────────────────────────────────

def process_student(student: dict, counter: int, dry_run: bool = False) -> bool:
    name      = student.get("name", "Unknown")
    cert_type = student.get("cert_type", "Completion")
    cert_id   = _generate_cert_id(student)

    print(f"\n{'─'*55}")
    print(f"  👤  {name}  ({cert_type})")
    print(f"  🆔  {cert_id}")

    # Step 1 – Generate personalized text
    appreciation_text = generate_appreciation_text(student)
    preview = appreciation_text.replace("\n", " | ")[:80]
    print(f"  📝  {preview}...")

    if dry_run:
        print("  [DRY RUN] Skipping PDF generation and email.")
        return True

    # Step 2 – Build certificate PDF
    student["cert_id"] = cert_id
    cert_path = build_certificate(student, cert_id, appreciation_text)

    # Step 3 – Send email
    email_ok = send_certificate_email(student, cert_path)

    # Step 4 – Update verification store
    verification = _load_verification()
    verification[cert_id] = {
        "name":        name,
        "program":     "AI/ML PEP 2026",
        "dept":        student.get("dept", ""),
        "cert_type":   cert_type,
        "issued_date": datetime.now().strftime("%d %B %Y"),
        "email":       student.get("email", ""),
    }
    _save_verification(verification)

    # Step 5 – Write status back to Google Sheet
    status = "✅ Certificate Sent" if email_ok else "📄 Generated (Email Failed)"
    write_back_status(student.get("_row_index", 0), cert_id, status)

    return True


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="PEP Certificate Pipeline")
    parser.add_argument("--dry-run", action="store_true",
                        help="Preview pipeline without generating or sending")
    args = parser.parse_args()

    print("╔══════════════════════════════════════════════════════╗")
    print("║          🎓  PEP Certificate Pipeline                ║")
    print("╚══════════════════════════════════════════════════════╝")

    if args.dry_run:
        print("\n⚠️  DRY RUN — no PDFs or emails will be produced.\n")

    # Read Google Sheet
    print("📊 Reading Google Sheet...")
    students = get_ready_students()

    if students.empty:
        print("\n✅ No pending students. All certificates are up to date!")
        return

    print(f"   Found {len(students)} student(s) ready for processing.\n")

    # Determine starting counter
    verification = _load_verification()
    counter      = len(verification) + 1
    success      = 0

    for idx, row in students.iterrows():
        student = row.to_dict()
        student["_row_index"] = idx
        try:
            if process_student(student, counter, dry_run=args.dry_run):
                success  += 1
                counter  += 1
        except Exception as e:
            print(f"  ❌ Error processing {student.get('name', idx)}: {e}")

    print(f"\n{'═'*55}")
    print(f"  ✅  {success}/{len(students)} certificates processed successfully.")
    print(f"  📁  Output → pep_certificate/output/")
    print(f"{'═'*55}\n")


if __name__ == "__main__":
    main()
