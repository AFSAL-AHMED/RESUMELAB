# AI-Powered Resume Analysis - Usage Guide

## Overview
The resume automation project now includes AI-powered resume analysis using **Mistral AI** for intelligent feedback and ATS (Applicant Tracking System) scoring.

## Features

### 1. **5-Factor ATS Scoring**
Comprehensive ATS compatibility scoring with weighted factors:
- **Keyword Match (30%)** - Job-relevant keywords and skills
- **Formatting (25%)** - ATS-friendly structure and layout
- **Completeness (20%)** - Required sections and details
- **Experience Relevance (15%)** - Years and industry fit
- **Education Match (10%)** - Degree and field alignment

### 2. **AI-Powered Feedback**
- Content quality assessment (0-10 score)
- Grammar and clarity analysis
- Specific strengths and weaknesses
- Quantifiable achievement detection

### 3. **Keyword Analysis**
- Matched keywords from job description
- Missing critical keywords
- Keyword density calculation
- Optimization suggestions

### 4. **Actionable Recommendations**
Prioritized suggestions (High/Medium/Low) across:
- ATS optimization
- Content improvement
- Grammar fixes
- Formatting enhancements

---

## Setup

### Step 1: Get Mistral AI API Key
1. Go to https://console.mistral.ai/
2. Sign up or log in
3. Create an API key
4. Copy your API key

### Step 2: Configure Environment
Open the `.env` file and add your API key:
```
MISTRAL_API_KEY=your_actual_api_key_here
```

### Step 3: Install Dependencies (Already Done)
```bash
pip install mistralai python-dotenv PyPDF2
```

---

## Usage

### Option 1: Test with Existing Resume

Run the test script to analyze a resume from your `resumes/` folder:

```bash
python test_analyzer.py
```

This will:
- Pick a resume PDF from the resumes folder
- Run 2 analyses:
  1. General analysis (no job description)
  2. Targeted analysis (with sample job description)
- Display detailed reports with ATS scores, feedback, and recommendations

### Option 2: Analyze Specific Resume

Create a new Python script:

```python
from resume_analyzer import ResumeAnalyzer

# Initialize analyzer
analyzer = ResumeAnalyzer()

# Analyze a specific resume PDF
result = analyzer.analyze_pdf(
    "resumes/Resume_John_Doe.pdf",
    job_description="Your job description here (optional)"
)

# Display the analysis
analyzer.display_analysis(result)
```

### Option 3: Analyze Resume Text

If you have resume text (not PDF):

```python
from resume_analyzer import ResumeAnalyzer

analyzer = ResumeAnalyzer()

resume_text = """
Your resume content here...
"""

job_description = """
Job requirements here...
"""

result = analyzer.analyze_resume(resume_text, job_description)
analyzer.display_analysis(result)
```

---

## Sample Output

```
==================================================================================
📊 RESUME ANALYSIS REPORT
==================================================================================

🎯 OVERALL ATS SCORE: 78/100
   Good ATS compatibility. Focus on adding keywords and metrics to reach 85+.

📈 ATS SCORE BREAKDOWN:
----------------------------------------------------------------------------------
  • Keyword Match              82/100 (Weight: 30%) - Strong keyword presence
  • Formatting                 85/100 (Weight: 25%) - Clean structure, ATS-friendly
  • Completeness               68/100 (Weight: 20%) - Missing quantifiable achievements
  • Experience Relevance       75/100 (Weight: 15%) - 3 years experience matches requirement
  • Education Match            90/100 (Weight: 10%) - CS degree matches requirement

✅ STRENGTHS:
  • Clear section headers that ATS can parse
  • Strong action verbs in experience bullets
  • Relevant technical skills section

⚠️  WEAKNESSES:
  • Missing quantifiable achievements (e.g., 'improved performance by 40%')
  • Lacks 3 critical keywords from job description
  • Professional summary is too generic

📝 CONTENT QUALITY: 7/10
   Solid technical foundation but needs more specific metrics

🔑 KEYWORD ANALYSIS:
   Matched: Python, FastAPI, REST API, Docker, Git
   Missing: Kubernetes, CI/CD, Microservices, AWS
   Density: 2.3% (Optimal: 2-3%)

💡 TOP RECOMMENDATIONS:
  1. [ATS - Keywords] Add 'Kubernetes', 'CI/CD', and 'Microservices' if you have experience
  2. [Content - Metrics] Add quantifiable metrics to each role
  3. [Content - Summary] Rewrite professional summary for impact

==================================================================================
```

---

## Understanding Your ATS Score

| Score Range | Interpretation | Action |
|-------------|---------------|--------|
| 85-100 | Excellent | Resume is highly optimized for ATS |
| 70-84 | Good | Few improvements needed |
| 50-69 | Moderate | Significant optimization required |
| Below 50 | Poor | Major restructuring needed |

---

## Tips for Improving ATS Score

### 1. **Boost Keyword Match (30% weight)**
- Use exact keywords from job description
- Include technical skills mentioned in JD
- Add industry-specific terminology
- Don't keyword stuff - keep it natural

### 2. **Optimize Formatting (25% weight)**
- Use standard section headers (Experience, Education, Skills)
- Avoid tables, text boxes, headers/footers
- Use simple bullet points
- Stick to common fonts (Arial, Calibri, Times New Roman)

### 3. **Improve Completeness (20% weight)**
- Add quantifiable achievements (numbers, percentages)
- Include company names, job titles, dates
- Add education details (degree, institution, year)
- Ensure contact info is prominent

### 4. **Enhance Experience Relevance (15% weight)**
- Highlight relevant industry experience
- Emphasize recent roles
- Show career progression
- Align experience with JD requirements

### 5. **Match Education Requirements (10% weight)**
- Include your degree and field of study
- Add relevant certifications
- Mention GPA if strong (3.5+)

---

## Workflow Integration

You can integrate the analyzer into your existing workflow:

1. Generate resume using `main.py`
2. Analyze the generated PDF
3. Review feedback and recommendations
4. Update Google Sheet with improvements
5. Regenerate and re-analyze

---

## Troubleshooting

### Error: "Mistral API key not found"
- Make sure you've created the `.env` file
- Ensure `MISTRAL_API_KEY=your_key` is set correctly
- No spaces around the `=` sign

### Error: "No PDF files found"
- Generate a resume first: `python main.py`
- Ensure PDFs are in the `resumes/` folder

### Rate Limiting
Mistral AI has rate limits on API calls. If you hit the limit:
- Wait a few minutes before trying again
- Consider using `mistral-medium` or `mistral-small` for faster processing

---

## Cost Considerations

Mistral AI pricing (approximate):
- **mistral-large-latest**: Most accurate, higher cost (~$0.008/1K tokens)
- **mistral-medium**: Good balance (~$0.0027/1K tokens)
- **mistral-small**: Fastest, lowest cost (~$0.001/1K tokens)

Each resume analysis uses approximately 2,000-4,000 tokens.

To change the model, edit `resume_analyzer.py`:
```python
analyzer = ResumeAnalyzer(model="mistral-medium")
```

---

## Next Steps

1. ✅ Set your Mistral API key in `.env`
2. ✅ Run `python test_analyzer.py` to test
3. ✅ Review the analysis output
4. ✅ Optimize your resume based on recommendations
5. ✅ Re-generate and re-analyze to track improvement

---

## Support

For issues or questions:
- Check the error messages for specific guidance
- Review the ATS scoring factors in the implementation plan
- Ensure all dependencies are installed correctly
