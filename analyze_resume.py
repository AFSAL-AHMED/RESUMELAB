"""
Resume ATS Score Analyzer
=========================
Simple script to analyze any resume and get ATS score

Usage:
    python analyze_resume.py
"""

from resume_analyzer import ResumeAnalyzer
import os

def list_resumes():
    """Show all available resumes"""
    resumes_dir = "resumes"
    if not os.path.exists(resumes_dir):
        print("❌ No 'resumes' folder found!")
        return []
    
    pdf_files = [f for f in os.listdir(resumes_dir) if f.endswith('.pdf')]
    return pdf_files

def analyze_resume():
    """Main function to analyze a resume"""
    
    print("\n" + "="*70)
    print("🎯 RESUME ATS SCORE ANALYZER")
    print("="*70)
    
    # List available resumes
    resumes = list_resumes()
    
    if not resumes:
        print("\n❌ No PDF resumes found in 'resumes' folder")
        print("💡 Generate a resume first using: python main.py")
        return
    
    print("\n📁 Available resumes:")
    for i, resume in enumerate(resumes, 1):
        print(f"   {i}. {resume}")
    
    # Get user choice
    print("\n" + "-"*70)
    choice = input("Enter resume number to analyze (or press Enter for #1): ").strip()
    
    if not choice:
        choice = "1"
    
    try:
        resume_index = int(choice) - 1
        if resume_index < 0 or resume_index >= len(resumes):
            print("❌ Invalid choice!")
            return
    except ValueError:
        print("❌ Please enter a number!")
        return
    
    selected_resume = os.path.join("resumes", resumes[resume_index])
    
    # Ask for job description (optional)
    print("\n" + "-"*70)
    print("📋 Job Description (Optional)")
    print("   - Press Enter to skip (general analysis)")
    print("   - Or paste job description below, then press Enter twice:")
    print("-"*70)
    
    lines = []
    print()
    while True:
        line = input()
        if line == "" and len(lines) > 0:
            break
        if line == "" and len(lines) == 0:
            print("   Skipping job description (general analysis)")
            break
        lines.append(line)
    
    job_description = "\n".join(lines)
    
    # Choose model
    print("\n" + "-"*70)
    print("🤖 Choose AI Model:")
    print("   1. phi3 (Faster, 2.2 GB - RECOMMENDED)")
    print("   2. mistral (Better quality, 4.4 GB - Slower)")
    print("-"*70)
    model_choice = input("Enter model number (or press Enter for phi3): ").strip()
    
    if model_choice == "2":
        model = "mistral:latest"
    else:
        model = "phi3:latest"
    
    # Initialize analyzer
    print(f"\n🔧 Initializing analyzer with {model}...")
    try:
        analyzer = ResumeAnalyzer(model=model)
    except Exception as e:
        print(f"❌ Error initializing analyzer: {e}")
        print("💡 Make sure Ollama is running!")
        return
    
    # Analyze resume
    print(f"\n📊 Analyzing: {resumes[resume_index]}")
    print("⏳ Please wait... (this may take 10-30 seconds)\n")
    
    result = analyzer.analyze_pdf(selected_resume, job_description)
    
    # Display results
    analyzer.display_analysis(result)
    
    # Quick summary
    if result['status'] == 'success':
        score = result['analysis']['ats_score']['overall_score']
        print("\n" + "="*70)
        print(f"✅ ANALYSIS COMPLETE!")
        print(f"🎯 Your ATS Score: {score}/100")
        
        if score >= 85:
            print("   Grade: A - Excellent! Resume is highly optimized")
        elif score >= 70:
            print("   Grade: B - Good, but room for improvement")
        elif score >= 50:
            print("   Grade: C - Needs significant optimization")
        else:
            print("   Grade: D/F - Major restructuring required")
        
        print("="*70)
    else:
        print("\n❌ Analysis failed!")
        print(f"   Error: {result.get('message', 'Unknown error')}")

if __name__ == "__main__":
    try:
        analyze_resume()
    except KeyboardInterrupt:
        print("\n\n❌ Cancelled by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
