import os
import json
import subprocess
from datetime import datetime

# Import relevant parts from main.py logic (or just replicate it)
# Since I can't easily import from main.py without side effects, I'll replicate the core logic

PLACEHOLDER_MAP = {
    "Full Name *": "<<FULL_NAME>>",
    "Email *": "<<EMAIL>>",
    "Phone Number": "<<PHONE>>",
    "LinkedIn Profile URL": "<<LINKEDIN>>",
    "GitHub Profile URL": "<<GITHUB>>",
    "Professional Summary / Career Objective": "<<PROFESSIONAL_SUMMARY>>",
    "Degree *": "<<DEGREE>>",
    "College Name *": "<<COLLEGE_NAME>>",
    "Year of Passing": "<<YEAR_OF_PASSING>>",
    "CGPA/Percentage": "<<CGPA>>",
    "Technical Skills * (List key programming languages, software, frameworks, etc.)": "<<TECHNICAL_SKILLS>>",
    "Soft Skills (e.g., Communication, Teamwork, Leadership)": "<<SOFT_SKILLS>>",
    "Languages Known (e.g., English, Spanish, Hindi)": "<<LANGUAGES>>",
    "Project 1 Name *": "<<PROJECT1_NAME>>",
    "Tech Stack Used * (for Project 1)": "<<PROJECT1_TECH>>",
    "Project 1 Description *": "<<PROJECT1_DESCRIPTION>>",
    "Project Links * (Live URL or GitHub Repository for Project 1)": "<<PROJECT1_LINK>>",
    "Role": "<<ROLE>>",
    "Company Name": "<<COMPANY_NAME>>",
    "Work Description (Key responsibilities and achievements)": "<<WORK_DESCRIPTION>>",
    "Achievements/Certifications": "<<ACHIEVEMENTS>>",
    "Interests/Hobbies": "<<INTERESTS>>"
}

SAMPLE_USER = {
    "Full Name *": "Bilal Siddiqui",
    "Email *": "bilal.security@example.com",
    "Phone Number": "99887 76655",
    "LinkedIn Profile URL": "https://linkedin.com/in/bilalsiddiqui",
    "GitHub Profile URL": "https://github.com/bilalproto",
    "Professional Summary / Career Objective": "Detail-oriented Cybersecurity enthusiast with a strong grasp of network security protocols and ethical hacking methodologies. Proficient in vulnerability assessment and penetration testing. Seeking an entry-level security analyst role to protect organizational data and infrastructure.",
    "Degree *": "B.Tech Computer Science (Cyber Security)",
    "College Name *": "B.S. Abdur Rahman Crescent Institute",
    "Year of Passing": "2025",
    "CGPA/Percentage": "8.6",
    "Technical Skills * (List key programming languages, software, frameworks, etc.)": "Linux (Kali), Python, Wireshark, Metasploit, SQL Injection, Nmap, Burp Suite, Bash Scripting",
    "Soft Skills (e.g., Communication, Teamwork, Leadership)": "Critical Thinking, Risk Management, Integrity, Crisis Management",
    "Languages Known (e.g., English, Spanish, Hindi)": "English, Urdu, Hindi",
    "Project 1 Name *": "Automated Port Scanner & Vulnerability Detector",
    "Tech Stack Used * (for Project 1)": "Python, Nmap API, SQLite, JSON",
    "Project 1 Description *": "Developed a Python-based script to scan open ports on a local network and identify potential vulnerabilities. Integrated with the NVD (National Vulnerability Database) API to fetch CVE details for detected services.",
    "Project Links * (Live URL or GitHub Repository for Project 1)": "github.com/bilalproto/scanner",
    "Role": "Security Analyst Intern",
    "Company Name": "CyberSafe Interns",
    "Work Description (Key responsibilities and achievements)": "Conducted regular phishing simulation tests for university staff. Assisted in configuring firewalls and monitoring network traffic logs for suspicious activity using Splunk.",
    "Achievements/Certifications": "Certified Ethical Hacker (CEH) - Beginner, 1st Place in \"Capture The Flag\" (CTF) Regional Competition.",
    "Interests/Hobbies": "CTF Competitions, Lock Picking (Hobby), Cryptography puzzles."
}

def escape_latex(text):
    if not isinstance(text, str):
        text = str(text)
    latex_special_chars = {
        '&': r'\&', '%': r'\%', '$': r'\$', '#': r'\#', '_': r'\_',
        '{': r'\{', '}': r'\}', '~': r'\textasciitilde{}', '^': r'\textasciicircum{}',
    }
    for char, replacement in latex_special_chars.items():
        text = text.replace(char, replacement)
    return text

def render_sample(template_path, output_name):
    print(f"📄 Rendering {template_path}...")
    with open(template_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    for key, placeholder in PLACEHOLDER_MAP.items():
        value = escape_latex(SAMPLE_USER.get(key, "N/A"))
        content = content.replace(placeholder, value)
    
    temp_tex = f"{output_name}.tex"
    with open(temp_tex, 'w', encoding='utf-8') as f:
        f.write(content)
    
    try:
        subprocess.run(["pdflatex", "-interaction=nonstopmode", temp_tex], capture_output=True, timeout=30)
        print(f"✅ Generated {output_name}.pdf")
    except Exception as e:
        print(f"❌ Failed to generate {output_name}.pdf: {e}")
    
    # Cleanup aux files
    for ext in ['.aux', '.log', '.out', '.tex']:
        if os.path.exists(output_name + ext):
            os.remove(output_name + ext)

if __name__ == "__main__":
    templates = [
        "templates/resume_template.tex",
        "templates/modern_template.tex",
        "templates/ats_template.tex",
        "templates/classic_template.tex"
    ]
    
    os.makedirs("test_samples", exist_ok=True)
    os.chdir("test_samples")
    
    for t in templates:
        name = os.path.basename(t).replace(".tex", "")
        render_sample("../" + t, name)
