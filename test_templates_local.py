"""
Local Template Test - No Internet Required!
Tests all 4 templates without connecting to Google Sheets
"""

from main import fill_template, compile_to_pdf, RESUME_TEMPLATES
import os

print("="*70)
print("🎨 LOCAL TEMPLATE TEST (No Internet Needed!)")
print("="*70)

# Test data - Alex Rivera for Modern template
test_data = {
    "Full Name *": "Alex Rivera",
    "Email *": "alex.rivera@techmail.com",
    "Phone Number": "+1 (555) 234-5678",
    "LinkedIn Profile URL": "https://linkedin.com/in/alexrivera",
    "GitHub Profile URL": "https://github.com/alexrivera",
    
    "Professional Summary / Career Objective": "Dynamic full-stack developer with 3+ years of experience building scalable web applications.",
    
    "Degree *": "B.Tech in Computer Science",
    "College Name *": "MIT",
    "Year of Passing": "2021",
    "CGPA/Percentage": "3.9/4.0",
    
    "Technical Skills * (List key programming languages, software, frameworks, etc.)": "React, Node.js, TypeScript, Python, AWS, Docker, Kubernetes, MongoDB",
    "Soft Skills (e.g., Communication, Teamwork, Leadership)": "Agile Leadership, Team Collaboration, Problem Solving",
    "Languages Known (e.g., English, Spanish, Hindi)": "English (Native), Spanish (Fluent)",
    
    "Project 1 Name *": "Real-Time Chat Platform",
    "Project 1 Description *": "Built scalable chat app supporting 50K+ concurrent users with WebSocket technology.",
    "Tech Stack Used * (for Project 1)": "React, Node.js, Socket.io, MongoDB, Redis",
    "Project Links * (Live URL or GitHub Repository for Project 1)": "https://github.com/alexrivera/chat-platform",
    
    "Project 2 Name": "AI Code Assistant",
    "Project 2 Description": "Developed AI-powered code completion tool helping developers write code 40% faster.",
    "Tech Stack Used (for Project 2)": "Python, OpenAI API, FastAPI, React",
    "Project Links (Live URL or GitHub Repository for Project 2)": "https://github.com/alexrivera/ai-assistant",
    
    "Project 3 Name": "E-Learning Platform",
    "Project 3 Description": "Online learning platform with video streaming and progress tracking.",
    "Tech Stack Used (for Project 3)": "Next.js, AWS Lambda, DynamoDB, Stripe",
    "Project Links (Live URL or GitHub Repository for Project 3)": "https://github.com/alexrivera/elearning",
    
    "Role": "Senior Full Stack Developer",
    "Company Name": "TechStartup Inc.",
    "Work Description (Key responsibilities and achievements)": "Led microservices development serving 500K users. Reduced API latency by 60%.",
    
    "Achievements/Certifications": "• AWS Certified Solutions Architect\\n• Winner - HackMIT 2022\\n• Open source contributor",
    "Interests/Hobbies": "Open source, Tech blogging, Photography",
    
    "Choose Your Resume Template": "Modern"  # This is what we're testing!
}

# Test which template the user selected
print(f"\n📝 User selected: {test_data.get('Choose Your Resume Template', 'None')}")

# Test each template manually
templates_to_test = [
    ("Modern", "modern"),
    ("Classic", "classic"),
    ("ATS-Friendly", "ats"),
    ("Professional", "professional")
]

successful = 0
failed = 0

for display_name, template_key in templates_to_test:
    print(f"\n{'='*70}")
    print(f"Testing: {display_name} Template")
    print(f"{'='*70}")
    
    try:
        # Get template path
        template_path = RESUME_TEMPLATES.get(template_key)
        print(f"📖 Template: {template_path}")
        
        # Fill template
        filled_content = fill_template(test_data, template_path)
        print(f"✅ Template filled successfully")
        
        # Compile PDF
        pdf_name = f"Test_{display_name}_Alex_Rivera"
        pdf_path = compile_to_pdf(filled_content, pdf_name)
        
        if pdf_path and os.path.exists(pdf_path):
            file_size = os.path.getsize(pdf_path) / 1024  # KB
            print(f"✅ PDF generated: {pdf_path}")
            print(f"   Size: {file_size:.1f} KB")
            successful += 1
        else:
            print(f"❌ PDF generation failed")
            failed += 1
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        failed += 1

print(f"\n{'='*70}")
print(f"📊 RESULTS")
print(f"{'='*70}")
print(f"✅ Successful: {successful}/4")
print(f"❌ Failed: {failed}/4")
print(f"\n📂 Check your resumes/ folder for the generated PDFs!")
print(f"   You should see 4 different styled resumes for Alex Rivera")
print(f"\n🎨 Compare the visual differences:")
print(f"   • Modern - Blue colors, contemporary")
print(f"   • Classic - Black/white, traditional")
print(f"   • ATS - Simple, scannable")
print(f"   • Professional - Balanced")
