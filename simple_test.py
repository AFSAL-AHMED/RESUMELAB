"""
Simple Resume Analyzer Test
Uses a more concise prompt for faster testing
"""
from resume_analyzer import ResumeAnalyzer
import os

print("="*60)
print("SIMPLE RESUME ANALYSIS TEST")
print("="*60)

# Find a resume
resumes_dir = "resumes"
pdf_files = [f for f in os.listdir(resumes_dir) if f.endswith('.pdf')]

if not pdf_files:
    print("No PDFs found in resumes folder")
    exit(1)

resume_path = os.path.join(resumes_dir, pdf_files[0])
print(f"\n📄 Analyzing: {pdf_files[0]}")

# Try with phi3 (faster)
print("\nUsing phi3 model for faster results...")
analyzer = ResumeAnalyzer(model="phi3:latest")

# Simple analysis
print("Starting analysis...\n")
result = analyzer.analyze_pdf(resume_path)

if result['status'] == 'success':
    print("\n✅ SUCCESS!")
    ats_score = result['analysis'].get('ats_score', {})
    print(f"\n🎯 ATS Score: {ats_score.get('overall_score', 'N/A')}/100")
    
    # Show breakdown
    breakdown = ats_score.get('breakdown', {})
    if breakdown:
        print("\n📈 Breakdown:")
        for factor, details in breakdown.items():
            print(f"  • {factor}: {details.get('score', 'N/A')}/100")
else:
    print(f"\n❌ Error: {result.get('message', 'Unknown error')}")
    print(f"Details: {result.get('error', '')}")

print("\n" + "="*60)
