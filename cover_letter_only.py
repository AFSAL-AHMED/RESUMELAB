"""
Cover Letter Generator (Standalone)
=====================================
Generate a cover letter PDF without needing Google Sheets or a resume form.

Usage:
    python cover_letter_only.py
    python cover_letter_only.py --job-desc job_description.txt

Supports job description files:
    - .txt  : Plain text file with the job description
    - .pdf  : PDF file (requires PyMuPDF: pip install pymupdf)
"""

import os
import sys
import subprocess
import argparse

# Fix Unicode encoding for Windows console
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

# ============ CONFIGURATION ============
OUTPUT_DIR = "resumes"

COVER_LETTER_TEMPLATES = {
    "1": ("Technology/IT",     "templates/cover_letter_technology.tex"),
    "2": ("Business/Finance",  "templates/cover_letter_business.tex"),
    "3": ("General/Other",     "templates/cover_letter_generic.tex"),
    "4": ("Healthcare",        "templates/cover_letter_generic.tex"),
    "5": ("Education",         "templates/cover_letter_generic.tex"),
    "6": ("Marketing/Sales",   "templates/cover_letter_business.tex"),
    "7": ("Engineering",       "templates/cover_letter_generic.tex"),
}

# ============ HELPERS ============

def escape_latex(text):
    """Escape special LaTeX characters."""
    if not isinstance(text, str):
        text = str(text)
    replacements = {
        '&': r'\&', '%': r'\%', '$': r'\$', '#': r'\#',
        '_': r'\_', '{': r'\{', '}': r'\}',
        '~': r'\textasciitilde{}', '^': r'\textasciicircum{}',
    }
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    return text


def read_job_description(filepath):
    """Read job description from a .txt or .pdf file."""
    if not os.path.exists(filepath):
        print(f"❌ File not found: {filepath}")
        return None

    ext = os.path.splitext(filepath)[1].lower()

    if ext == ".txt":
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read().strip()

    elif ext == ".pdf":
        try:
            import fitz  # PyMuPDF
            doc = fitz.open(filepath)
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            return text.strip()
        except ImportError:
            print("⚠️  PyMuPDF not installed. Install it with: pip install pymupdf")
            print("   Continuing without job description from PDF...\n")
            return None
        except Exception as e:
            print(f"⚠️  Could not read PDF: {e}")
            return None
    else:
        print(f"⚠️  Unsupported file type: {ext}. Use .txt or .pdf")
        return None


def prompt(label, default="", required=False, multiline=False):
    """Interactive prompt helper."""
    if default:
        display_label = f"  {label} [{default}]: "
    else:
        display_label = f"  {label}: "

    if multiline:
        print(f"  {label} (press Enter twice to finish):")
        lines = []
        while True:
            line = input("    ")
            if line == "" and lines and lines[-1] == "":
                break
            lines.append(line)
        value = " ".join(l for l in lines if l.strip())
        return value.strip() if value.strip() else default

    while True:
        value = input(display_label).strip()
        if not value:
            if default:
                return default
            if required:
                print(f"    ⚠️  This field is required.")
                continue
        return value if value else default


def choose_template():
    """Let user pick a cover letter template by industry."""
    print("\n  Choose your industry:")
    for key, (label, _) in COVER_LETTER_TEMPLATES.items():
        print(f"    {key}. {label}")
    while True:
        choice = input("  Your choice [1-7, default=3]: ").strip() or "3"
        if choice in COVER_LETTER_TEMPLATES:
            label, path = COVER_LETTER_TEMPLATES[choice]
            print(f"  ✅ Selected: {label}")
            return path, label
        print("  ⚠️  Invalid choice. Please enter 1-7.")


def compile_to_pdf(tex_content, output_name, output_dir=OUTPUT_DIR):
    """Compile LaTeX content to PDF using pdflatex."""
    os.makedirs(output_dir, exist_ok=True)

    safe_name = "".join(c for c in output_name if c.isalnum() or c in (' ', '-', '_')).strip()
    safe_name = safe_name.replace(' ', '_')

    tex_filepath = os.path.join(output_dir, f"{safe_name}.tex")

    print(f"\n💾 Saving LaTeX file: {tex_filepath}")
    with open(tex_filepath, 'w', encoding='utf-8') as f:
        f.write(tex_content)

    print("⚙️  Compiling PDF with pdflatex...")
    try:
        for _ in range(2):  # Run twice for proper rendering
            result = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "-output-directory", output_dir, tex_filepath],
                capture_output=True, text=True, timeout=120
            )

        pdf_path = os.path.join(output_dir, f"{safe_name}.pdf")

        if os.path.exists(pdf_path):
            print(f"✅ Cover letter PDF saved: {os.path.abspath(pdf_path)}")
            # Cleanup auxiliary files
            for ext in ['.aux', '.log', '.out', '.toc', '.synctex.gz', '.tex']:
                aux = os.path.join(output_dir, f"{safe_name}{ext}")
                if os.path.exists(aux):
                    os.remove(aux)
            print("🧹 Cleaned up temp files.")
            return pdf_path
        else:
            print("❌ PDF was not generated. Is pdflatex (MiKTeX) installed?")
            return None

    except subprocess.TimeoutExpired:
        print("❌ pdflatex timed out.")
        return None
    except FileNotFoundError:
        print("❌ pdflatex not found. Install MiKTeX and add it to PATH.")
        return None


# ============ MAIN ============

def main():
    parser = argparse.ArgumentParser(description="Generate a cover letter PDF standalone.")
    parser.add_argument(
        "--job-desc", "-j",
        metavar="FILE",
        help="Path to job description file (.txt or .pdf). Used to display context while you fill in details."
    )
    args = parser.parse_args()

    print("\n" + "="*65)
    print("📝  COVER LETTER GENERATOR  (Standalone Mode)")
    print("="*65)
    print("Fill in your details below. Press Enter to accept defaults.\n")

    # --- Load and display job description if provided ---
    job_desc_text = None
    if args.job_desc:
        print(f"📄 Loading job description from: {args.job_desc}")
        job_desc_text = read_job_description(args.job_desc)
        if job_desc_text:
            print("\n" + "-"*65)
            print("📋 JOB DESCRIPTION PREVIEW (first 800 chars):")
            print("-"*65)
            print(job_desc_text[:800] + ("..." if len(job_desc_text) > 800 else ""))
            print("-"*65 + "\n")
            print("💡 Use the above job description to tailor your answers below.\n")

    # ---- Personal Info ----
    print("── PERSONAL INFORMATION ──────────────────────────────────")
    full_name     = prompt("Full Name", required=True)
    email         = prompt("Email", required=True)
    phone         = prompt("Phone Number", required=True)
    linkedin      = prompt("LinkedIn URL", default="https://linkedin.com/in/yourprofile")
    github        = prompt("GitHub URL",   default="https://github.com/yourprofile")

    # ---- Education ----
    print("\n── EDUCATION ─────────────────────────────────────────────")
    degree        = prompt("Degree (e.g. B.Tech Computer Science)", default="B.Tech Computer Science")
    college       = prompt("College/University Name", required=True)
    cgpa          = prompt("CGPA / Percentage", default="8.0")

    # ---- Skills ----
    print("\n── SKILLS ────────────────────────────────────────────────")
    tech_skills   = prompt("Technical Skills (comma separated)", default="Python, Machine Learning, Data Analysis")
    soft_skills   = prompt("Soft Skills (comma separated)",      default="Communication, Teamwork, Problem Solving")
    languages     = prompt("Languages Known",                    default="English, Hindi")

    # ---- Application Type ----
    print("\n── APPLICATION TYPE ──────────────────────────────────────")
    print("  1. Internship  (2nd/3rd year student)")
    print("  2. Full-time Job  (Graduate / Experienced)")
    app_type_choice = input("  Your choice [1/2, default=1]: ").strip() or "1"
    is_internship = (app_type_choice != "2")
    app_type_label = "Internship" if is_internship else "Full-time Position"
    print(f"  ✅ Applying for: {app_type_label}")

    # ---- Target Job ----
    print("\n── TARGET JOB ────────────────────────────────────────────")
    if job_desc_text:
        print("  💡 Refer to the job description preview shown above.\n")
    company       = prompt("Target Company Name", required=True)
    position      = prompt(f"Target {app_type_label} / Job Title", required=True)

    # ---- Cover Letter Content ----
    print("\n── COVER LETTER CONTENT ──────────────────────────────────")
    print("  💡 Tip: Mention specific reasons related to the company/role.")
    interest_default = (
        f"I am excited about the opportunity to intern at {company} and gain hands-on experience in a real-world environment. "
        f"Your work in the field aligns closely with my academic interests and career goals."
        if is_internship else
        f"I am impressed by {company}'s reputation for innovation and impact in the industry, and I am excited to contribute my skills to your team."
    )
    company_interest = prompt(
        "Why are you interested in this company?",
        default=interest_default,
        multiline=False
    )

    print()
    achievements_default = (
        "Completed coursework in relevant technical areas and applied them in personal and college projects. "
        "Consistently maintained strong academic performance and demonstrated the ability to learn new technologies quickly."
        if is_internship else
        "Developed and deployed a machine learning model that improved accuracy by 15%. Led a team project that delivered on time and received commendation from faculty."
    )
    print("  💡 Tip: List 2-3 achievements or projects relevant to the role.")
    key_achievements = prompt(
        "Key Achievements / Projects (relevant to this role)",
        default=achievements_default,
        multiline=False
    )

    print()
    project_name  = prompt("Project Name (any personal, college, or open-source project)", default="College Project")
    project_desc  = prompt("Project Description (brief)", default="Built a solution to solve a real-world problem using modern technologies.")
    project_tech  = prompt("Tech Stack Used",           default="Python, HTML, CSS, JavaScript")

    additional    = prompt("Additional Notes (optional, press Enter to skip)", default="")

    # ---- Template Selection ----
    print("\n── CHOOSE TEMPLATE ───────────────────────────────────────")
    template_path, industry = choose_template()

    # ---- Build user_data dict ----
    user_data = {
        "Full Name *":          full_name,
        "Email *":              email,
        "Phone Number":         phone,
        "LinkedIn Profile URL": linkedin,
        "GitHub Profile URL":   github,
        "Degree *":             degree,
        "College Name *":       college,
        "CGPA/Percentage":      cgpa,
        "Technical Skills * (List key programming languages, software, frameworks, etc.)": tech_skills,
        "Soft Skills (e.g., Communication, Teamwork, Leadership)": soft_skills,
        "Languages Known (e.g., English, Spanish, Hindi)": languages,
        "Target Company Name":  company,
        "Target Position/Job Title": position,
        "Company Interest( Why are you interested in this company?)": company_interest,
        "Key Achievements(List 2-3 specific achievements or experiences most relevant to this position)": key_achievements,
        "Project 1 Name *":     project_name,
        "Project 1 Description *": project_desc,
        "Tech Stack Used * (for Project 1)": project_tech,
        "Additional Notes":     additional if additional else "",
        # Also keep "Industry Type" for any template that references it
        "Industry Type":        industry,
    }

    # ---- Fill Template ----
    PLACEHOLDER_MAP = {
        "Full Name *": "<<FULL_NAME>>",
        "Email *": "<<EMAIL>>",
        "Phone Number": "<<PHONE>>",
        "LinkedIn Profile URL": "<<LINKEDIN>>",
        "GitHub Profile URL": "<<GITHUB>>",
        "Degree *": "<<DEGREE>>",
        "College Name *": "<<COLLEGE_NAME>>",
        "CGPA/Percentage": "<<CGPA>>",
        "Technical Skills * (List key programming languages, software, frameworks, etc.)": "<<TECHNICAL_SKILLS>>",
        "Soft Skills (e.g., Communication, Teamwork, Leadership)": "<<SOFT_SKILLS>>",
        "Languages Known (e.g., English, Spanish, Hindi)": "<<LANGUAGES>>",
        "Target Company Name": "<<TARGET_COMPANY>>",
        "Target Position/Job Title": "<<TARGET_POSITION>>",
        "Company Interest( Why are you interested in this company?)": "<<COMPANY_INTEREST>>",
        "Key Achievements(List 2-3 specific achievements or experiences most relevant to this position)": "<<KEY_ACHIEVEMENTS>>",
        "Project 1 Name *": "<<PROJECT1_NAME>>",
        "Project 1 Description *": "<<PROJECT1_DESCRIPTION>>",
        "Tech Stack Used * (for Project 1)": "<<PROJECT1_TECH>>",
        "Additional Notes": "<<ADDITIONAL_NOTES>>",
    }

    print(f"\n📖 Reading template: {template_path}")
    with open(template_path, 'r', encoding='utf-8') as f:
        content = f.read()

    for col, placeholder in PLACEHOLDER_MAP.items():
        value = user_data.get(col, "")
        if not value or str(value).strip() == "":
            value = "N/A"
        content = content.replace(placeholder, escape_latex(str(value)))

    # ---- Generate PDF ----
    filename = f"CoverLetter_{full_name}_{company}_{position}"
    pdf_path = compile_to_pdf(content, filename)

    if pdf_path:
        print("\n" + "="*65)
        print("🎉 COVER LETTER GENERATED SUCCESSFULLY!")
        print(f"📁 File: {os.path.abspath(pdf_path)}")
        print("="*65)
        # Auto-open the PDF on Windows
        try:
            os.startfile(os.path.abspath(pdf_path))
            print("📂 Opening PDF automatically...")
        except Exception:
            pass
    else:
        print("\n❌ Cover letter generation failed. Check the errors above.")


if __name__ == "__main__":
    main()
