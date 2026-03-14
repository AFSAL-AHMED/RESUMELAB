"""
Test script for Resume Analyzer with Mistral AI
================================================
Tests the AI-powered resume analysis functionality
"""

import os
from resume_analyzer import ResumeAnalyzer

def test_with_sample_resume():
    """Test analyzer with a resume from the resumes folder"""
    
    print("="*90)
    print("🧪 TESTING RESUME ANALYZER WITH MISTRAL AI")
    print("="*90)
    
    # Initialize analyzer
    try:
        analyzer = ResumeAnalyzer()
        print("✅ Resume Analyzer initialized successfully with local Ollama!")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n💡 Make sure Ollama is running: ollama serve")
        print("   And that mistral model is available: ollama pull mistral")
        return
    
    # Find a sample resume in the resumes folder
    resumes_dir = "resumes"
    if not os.path.exists(resumes_dir):
        print(f"❌ Resumes directory not found: {resumes_dir}")
        return
    
    # Get first PDF file in resumes directory
    pdf_files = [f for f in os.listdir(resumes_dir) if f.endswith('.pdf')]
    
    if not pdf_files:
        print(f"❌ No PDF files found in {resumes_dir}")
        print("💡 Generate a resume first using: python main.py")
        return
    
    # Use the first resume found
    resume_path = os.path.join(resumes_dir, pdf_files[0])
    print(f"\n📄 Testing with resume: {pdf_files[0]}")
    
    # Sample job description (you can modify this)
    job_description = """
    Software Engineer - Backend Development
    
    We are looking for a talented Backend Developer to join our team.
    
    Requirements:
    - 2+ years of experience in backend development
    - Strong proficiency in Python, FastAPI, and REST API development
    - Experience with databases (PostgreSQL, MongoDB)
    - Knowledge of Docker and containerization
    - Experience with cloud platforms (AWS, GCP, or Azure)
    - Familiarity with CI/CD pipelines and DevOps practices
    - Understanding of microservices architecture
    - Strong problem-solving and communication skills
    
    Nice to have:
    - Experience with Kubernetes
    - Knowledge of GraphQL
    - Machine Learning background
    
    Education:
    - Bachelor's degree in Computer Science or related field
    """
    
    print("\n" + "="*90)
    print("TEST 1: Analysis WITHOUT Job Description (General Analysis)")
    print("="*90)
    
    # Test 1: Analysis without job description
    result1 = analyzer.analyze_pdf(resume_path)
    analyzer.display_analysis(result1)
    
    print("\n\n" + "="*90)
    print("TEST 2: Analysis WITH Job Description (Targeted Analysis)")
    print("="*90)
    
    # Test 2: Analysis with job description
    result2 = analyzer.analyze_pdf(resume_path, job_description)
    analyzer.display_analysis(result2)
    
    # Compare scores
    if result1["status"] == "success" and result2["status"] == "success":
        score1 = result1["analysis"]["ats_score"]["overall_score"]
        score2 = result2["analysis"]["ats_score"]["overall_score"]
        
        print("\n" + "="*90)
        print("📊 COMPARISON:")
        print("="*90)
        print(f"General Analysis Score:  {score1}/100")
        print(f"Targeted Analysis Score: {score2}/100")
        print(f"Difference:              {abs(score2 - score1)} points")
        
        if score2 > score1:
            print("✅ Resume matches the job description well!")
        elif score2 < score1:
            print("⚠️  Resume could be better optimized for this specific job")
        else:
            print("➖ Scores are similar")
    
    print("\n" + "="*90)
    print("✅ Testing complete!")
    print("="*90)


def test_text_analysis():
    """Test analyzer with direct text input"""
    
    print("\n" + "="*90)
    print("🧪 TESTING WITH SAMPLE TEXT")
    print("="*90)
    
    sample_resume = """
    John Doe
    Software Engineer
    Email: john.doe@email.com | Phone: (555) 123-4567
    LinkedIn: linkedin.com/in/johndoe | GitHub: github.com/johndoe
    
    PROFESSIONAL SUMMARY
    Experienced software engineer with 3 years of expertise in backend development and API design.
    
    TECHNICAL SKILLS
    Languages: Python, JavaScript, Java
    Frameworks: FastAPI, Django, React
    Tools: Docker, Git, PostgreSQL
    
    WORK EXPERIENCE
    Senior Software Engineer | Tech Corp | 2022 - Present
    - Developed REST APIs using FastAPI
    - Improved system performance
    - Working with cloud technologies
    
    EDUCATION
    Bachelor of Science in Computer Science
    University of Technology | 2021
    GPA: 3.8/4.0
    
    PROJECTS
    E-commerce API Platform
    Built a scalable REST API for an online marketplace
    Tech: Python, FastAPI, PostgreSQL, Docker
    """
    
    try:
        analyzer = ResumeAnalyzer()
        result = analyzer.analyze_resume(sample_resume, "")
        analyzer.display_analysis(result)
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n💡 Make sure Ollama is running and mistral model is available")


if __name__ == "__main__":
    # Run test with actual resume PDF
    test_with_sample_resume()
    
    # Uncomment to test with sample text
    # test_text_analysis()
