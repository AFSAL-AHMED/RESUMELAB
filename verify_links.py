import os
from main import generate_resume

TEST_USER = {
    "Full Name *": "LinkedIn GitHub Test",
    "Email *": "test.links@example.com",
    "Phone Number": "12345 67890",
    "LinkedIn Profile URL": "https://www.linkedin.com/in/riyaz-ahmed-dev",
    "GitHub Profile URL": "https://github.com/riyaz-ahmed",
    "Professional Summary / Career Objective": "Testing link display.",
    "Degree *": "B.E. Computer Science",
    "College Name *": "Anna University",
    "Year of Passing": "2026",
    "CGPA/Percentage": "9.0",
    "Technical Skills * (List key programming languages, software, frameworks, etc.)": "Python",
    "Soft Skills (e.g., Communication, Teamwork, Leadership)": "Communication",
    "Languages Known (e.g., English, Spanish, Hindi)": "English",
    "Project 1 Name *": "N/A",
    "Tech Stack Used * (for Project 1)": "N/A",
    "Project 1 Description *": "N/A",
    "Project Links * (Live URL or GitHub Repository for Project 1)": "N/A",
    "Role": "N/A",
    "Company Name": "N/A",
    "Work Description (Key responsibilities and achievements)": "N/A",
    "Achievements/Certifications": "N/A",
    "Interests/Hobbies": "Coding"
}

def verify_links():
    import sys
    sys.argv.append("no-ai") # Faster for testing
    print("🚀 Verifying visible URL display...")
    pdf_path = generate_resume(TEST_USER)
    print(f"✅ Generated: {pdf_path}")
    
    tex_path = pdf_path.replace(".pdf", ".tex")
    if os.path.exists(tex_path):
        with open(tex_path, 'r', encoding='utf-8') as f:
            content = f.read()
            if "riyaz-ahmed-dev" in content and "riyaz-ahmed" in content:
                print("🌟 SUCCESS: Actual URLs are visible in the LaTeX source!")
            else:
                print("❌ FAILURE: URLs not found in LaTeX source.")

if __name__ == "__main__":
    verify_links()
