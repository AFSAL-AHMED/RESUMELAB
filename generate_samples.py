"""
Generate sample resume PDFs for all 4 templates
This creates preview PDFs to show users what each template looks like
"""

from main import select_resume_template, fill_template, compile_to_pdf
import os

# Professional sample data
SAMPLE_DATA = {
    "Full Name *": "Sarah Johnson",
    "Email *": "sarah.johnson@email.com",
    "Phone Number": "+1 (555) 123-4567",
    "LinkedIn Profile URL": "https://linkedin.com/in/sarahjohnson",
    "GitHub Profile URL": "https://github.com/sarahjohnson",
    
    "Degree *": "B.Tech in Computer Science and Engineering",
    "College Name *": "Stanford University",
    "Year of Passing": "2023",
    "CGPA/Percentage": "3.8/4.0",
    
    "Technical Skills * (List key programming languages, software, frameworks, etc.)": "Python, JavaScript, React, Node.js, SQL, MongoDB, AWS, Docker, Git, REST APIs, TensorFlow, Flask",
    
    "Soft Skills (e.g., Communication, Teamwork, Leadership)": "Team Leadership, Problem Solving, Communication, Time Management, Agile Methodologies",
    
    "Languages Known (e.g., English, Spanish, Hindi)": "English (Native), Spanish (Intermediate), French (Basic)",
    
    "Professional Summary / Career Objective": "Results-driven software engineer with 2+ years of experience building scalable web applications. Passionate about clean code, user-centric design, and continuous learning. Seeking challenging opportunities to leverage technical expertise in full-stack development.",
    
    "Project 1 Name *": "E-Commerce Platform",
    "Project 1 Description *": "Built a full-stack e-commerce platform serving 10,000+ daily users with real-time inventory management, secure payment integration, and personalized recommendations.",
    "Tech Stack Used * (for Project 1)": "React, Node.js, MongoDB, Stripe API, AWS S3",
    "Project Links * (Live URL or GitHub Repository for Project 1)": "https://github.com/sarahjohnson/ecommerce-platform",
    
    "Project 2 Name": "AI Chat Assistant",
    "Project 2 Description": "Developed an intelligent chatbot using natural language processing to handle customer support queries with 85% accuracy, reducing response time by 60%.",
    "Tech Stack Used (for Project 2)": "Python, TensorFlow, Flask, OpenAI API",
    "Project Links (Live URL or GitHub Repository for Project 2)": "https://github.com/sarahjohnson/ai-chat-assistant",
    
    "Project 3 Name": "Task Management App",
    "Project 3 Description": "Created a collaborative task management application with real-time updates, team collaboration features, and analytics dashboard.",
    "Tech Stack Used (for Project 3)": "Vue.js, Firebase, WebSockets, Chart.js",
    "Project Links (Live URL or GitHub Repository for Project 3)": "https://github.com/sarahjohnson/taskmanager",
    
    "Role": "Software Engineer",
    "Company Name": "TechCorp Inc.",
    "Work Description (Key responsibilities and achievements)": "TechCorp Inc., Software Engineer, June 2021 - Present\\n• Developed microservices architecture serving 1M+ users\\n• Optimized database queries reducing response time by 40%\\n• Led team of 3 junior developers on major feature releases\\n• Implemented CI/CD pipeline improving deployment efficiency by 50%",
    
    "Achievements/Certifications": "• AWS Certified Solutions Architect\\n• Winner - University Hackathon 2022\\n• Published research paper on ML optimization\\n• Dean's List - All semesters\\n• Google Code Jam finalist 2021",
    
    "Interests/Hobbies": "Open source contributions, Technical blogging, Chess, Photography",
    
    "Industry Type": "Technology/IT",
}

print("="*70)
print("🎨 GENERATING SAMPLE RESUME PDFs FOR ALL TEMPLATES")
print("="*70)

# Template names and their display names
templates = [
    ("Modern", "Modern"),
    ("Classic", "Classic"),
    ("ATS-Friendly", "ATS-Friendly"),
    ("Professional", "Professional")
]

samples_dir = "samples"
if not os.path.exists(samples_dir):
    os.makedirs(samples_dir)
    print(f"📁 Created {samples_dir}/ directory")

successful = []
failed = []

for template_choice, template_name in templates:
    print(f"\n{'='*70}")
    print(f"📄 Generating: {template_name.upper()} Template")
    print(f"{'='*70}")
    
    try:
        # Set template preference
        SAMPLE_DATA["Choose Your Resume Template"] = template_choice
        
        # Select template
        from main import RESUME_TEMPLATES, DEFAULT_TEMPLATE
        template_mapping = {
            "modern": "modern",
            "classic": "classic",
            "ats-friendly": "ats",
            "professional": "professional"
        }
        
        template_key = template_mapping.get(template_choice.lower(), DEFAULT_TEMPLATE)
        template_path = RESUME_TEMPLATES.get(template_key)
        
        print(f"📖 Using template: {template_path}")
        
        # Fill template
        filled_content = fill_template(SAMPLE_DATA, template_path)
        
        # Compile to PDF with special naming for samples
        pdf_name = f"Sample_{template_name.replace('-', '_')}_Resume"
        pdf_path = compile_to_pdf(filled_content, pdf_name, output_dir=samples_dir)
        
        if pdf_path and os.path.exists(pdf_path):
            print(f"✅ SUCCESS: {template_name} template generated!")
            print(f"   📄 Location: {pdf_path}")
            successful.append((template_name, pdf_path))
        else:
            print(f"❌ FAILED: {template_name} template did not generate")
            failed.append(template_name)
            
    except Exception as e:
        print(f"❌ ERROR generating {template_name} template:")
        print(f"   {str(e)}")
        failed.append(template_name)
        import traceback
        traceback.print_exc()

print(f"\n\n{'='*70}")
print("📊 GENERATION SUMMARY")
print(f"{'='*70}")
print(f"✅ Successful: {len(successful)}/{len(templates)}")
print(f"❌ Failed: {len(failed)}/{len(templates)}")

if successful:
    print(f"\n✅ Successfully Generated:")
    for name, path in successful:
        print(f"   • {name}: {path}")

if failed:
    print(f"\n❌ Failed to Generate:")
    for name in failed:
        print(f"   • {name}")

print(f"\n{'='*70}")
print("🎉 Sample generation complete!")
print(f"{'='*70}")
print(f"\n📂 All samples saved to: {os.path.abspath(samples_dir)}/")
print("\nNext steps:")
print("1. Review the sample PDFs")
print("2. Upload to Google Drive or GitHub")
print("3. Add links to Google Form description")
