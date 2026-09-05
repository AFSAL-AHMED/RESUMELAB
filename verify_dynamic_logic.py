import os
import json
from main import generate_resume

# Define a person with very sparse data to test AI expansion and N/A removal
SPARSE_USER = {
    "Full Name *": "Riyaz Ahmed",
    "Email *": "riyaz.sample@example.com",
    "Phone Number": "91234 56789",
    "LinkedIn Profile URL": "N/A",  # This should be removed
    "GitHub Profile URL": "N/A",   # This should be removed
    "Professional Summary / Career Objective": "I am a student looking for an internship.", # Should be expanded by AI
    "Degree *": "B.E. Computer Science",
    "College Name *": "Anna University",
    "Year of Passing": "2026",
    "CGPA/Percentage": "9.0",
    "Technical Skills * (List key programming languages, software, frameworks, etc.)": "Python, Java",
    "Soft Skills (e.g., Communication, Teamwork, Leadership)": "Communication",
    "Languages Known (e.g., English, Spanish, Hindi)": "English",
    "Project 1 Name *": "N/A",  # Entire section should be removed
    "Tech Stack Used * (for Project 1)": "N/A",
    "Project 1 Description *": "N/A",
    "Project Links * (Live URL or GitHub Repository for Project 1)": "N/A",
    "Role": "N/A", # Entire section should be removed
    "Company Name": "N/A",
    "Work Description (Key responsibilities and achievements)": "N/A",
    "Achievements/Certifications": "N/A", # Entire section should be removed
    "Interests/Hobbies": "Coding, Reading" # Keep this
}

def verify_dynamic_resume():
    print("🚀 Running verification for AI-Enhanced Dynamic Resume Generation...")
    
    # Ensure resumes directory exists
    os.makedirs("resumes", exist_ok=True)
    
    # Test 1: Full AI Mode with header removal
    print("\n--- Test 1: Full AI Mode & Header Removal ---")
    try:
        pdf_path = generate_resume(SPARSE_USER)
        print(f"✅ Generated with AI: {pdf_path}")
    except Exception as e:
        print(f"❌ Error in Test 1: {e}")

    # Test 2: No-AI Mode
    import sys
    sys.argv.append("no-ai")
    print("\n--- Test 2: No-AI Mode ---")
    try:
        pdf_path = generate_resume(SPARSE_USER)
        print(f"✅ Generated without AI: {pdf_path}")
    except Exception as e:
        print(f"❌ Error in Test 2: {e}")

if __name__ == "__main__":
    verify_dynamic_resume()
