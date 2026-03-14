"""
Test script to verify all 4 resume templates compile correctly
"""

# Sample test data
test_data = {
    "Full Name *": "Sarah Johnson",
    "Email Address *": "sarah.johnson@email.com",
    "Phone Number *": "+1 (555) 123-4567",
    "LinkedIn Profile": "https://linkedin.com/in/sarahjohnson",
    "GitHub Profile": "https://github.com/sarahjohnson",
    
    "Degree *": "B.Tech in Computer Science",
    "College/University *": "Stanford University",
    "Graduation Year *": "2023",
    "CGPA/Percentage *": "3.8/4.0",
    
    "Technical Skills *": "Python, JavaScript, React, Node.js, SQL, AWS, Docker, Git, MongoDB, REST APIs",
    "Soft Skills": "Team Leadership, Problem Solving, Communication, Time Management",
    "Languages Known": "English (Native), Spanish (Intermediate), French (Basic)",
    
    "Professional Summary / Career Objective": "Results-driven software engineer with 2+ years of experience building scalable web applications. Passionate about clean code, user-centric design, and continuous learning.",
    
    "Project 1 Name *": "E-Commerce Platform",
    "Project 1 Description *": "Built a full-stack e-commerce platform serving 10,000+ daily users with real-time inventory management and payment integration.",
    "Project 1 Tech Stack Used *": "React,  Node.js, MongoDB, Stripe API, AWS S3",
    "Project 1 Link": "https://github.com/sarahjohnson/ecommerce",
    
    "Project 2 Name": "AI Chat Assistant",
    "Project 2 Description": "Developed an intelligent chatbot using natural language processing to handle customer support queries with 85% accuracy.",
    "Project 2 Tech Stack Used": "Python, TensorFlow, Flask, OpenAI API",
    "Project 2 Link": "https://github.com/sarahjohnson/ai-chat",
    
    "Project 3 Name": "Task Management App",
    "Project 3 Description": "Created a collaborative task management application with real-time updates and team collaboration features.",
    "Project 3 Tech Stack Used": "Vue.js, Firebase, WebSockets",
    "Project 3 Link": "https://github.com/sarahjohnson/taskapp",
    
    "Work Experience (Company, Role, Duration, Responsibilities)": "TechCorp Inc., Software Engineer, June 2021 - Present. Developed microservices architecture serving 1M+ users. Optimized database queries reducing response time by 40%.",
    
    "Achievements \u0026 Certifications": "• AWS Certified Solutions Architect\n• Winner - University Hackathon 2022\n• Published research paper on ML optimization\n• Dean's List - All semesters",
    
    "Industry Type": "Technology/IT",  # For auto-selection testing
}

# Test each template
templates_to_test = ["modern", "classic", "ats", "professional"]

print("="*60)
print("🧪 TESTING RESUME TEMPLATES")
print("="*60)

for template_name in templates_to_test:
    print(f"\n\n{'='*60}")
    print(f"Testing: {template_name.upper()} Template")
    print(f"{'='*60}")
    
    # Set template preference
    test_data["Template Preference"] = template_name
    
    try:
        # Import and run generation (you'll need to import from main.py)
        from main import generate_resume
        
        pdf_path = generate_resume(test_data)
        
        if pdf_path and os.path.exists(pdf_path):
            print(f"✅ SUCCESS: {template_name} template generated successfully!")
            print(f"   📄 File: {pdf_path}")
        else:
            print(f"❌ FAILED: {template_name} template did not generate properly")
            
    except Exception as e:
        print(f"❌ ERROR with {template_name} template:")
        print(f"   {str(e)}")

print("\n\n"  + "="*60)
print("✅ Template testing complete!")
print("="*60)
