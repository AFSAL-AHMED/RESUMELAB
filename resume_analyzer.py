"""
Resume Analyzer with Local Mistral (Ollama)
============================================
AI-powered resume analysis using local Mistral model through Ollama:
- Content quality feedback
- ATS (Applicant Tracking System) scoring with 5 weighted factors
- Keyword optimization
- Actionable recommendations
"""

import os
import json
import re
from typing import Dict, List, Optional
import ollama
import PyPDF2

class ResumeAnalyzer:
    """AI-powered resume analyzer using local Mistral via Ollama"""
    
    def __init__(self, model: str = "mistral"):
        """
        Initialize the Resume Analyzer
        
        Args:
            model: Ollama model to use (default: mistral)
                   Common options: mistral, mistral:latest, mistral:7b
        """
        self.model = model
        
        # Check if Ollama is running and model is available
        try:
            ollama.list()
            print(f"✅ Connected to Ollama. Using model: {self.model}")
        except Exception as e:
            print(f"⚠️  Warning: Could not connect to Ollama. Make sure Ollama is running.")
            print(f"   Error: {e}")
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """
        Extract text content from PDF file
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Extracted text content
        """
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                return text.strip()
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {e}")
    
    def analyze_resume(self, resume_text: str, job_description: str = "") -> Dict:
        """
        Perform complete resume analysis with AI-powered feedback and ATS scoring
        
        Args:
            resume_text: Resume content as text
            job_description: Optional job description for keyword matching
            
        Returns:
            Dictionary containing analysis results with:
            - ats_score: Overall score and breakdown by 5 factors
            - feedback: Strengths, weaknesses, content quality
            - keyword_analysis: Matched/missing keywords
            - recommendations: Prioritized actionable suggestions
            - section_analysis: Section completeness check
        """
        
        # Construct detailed prompt for Mistral AI
        prompt = self._build_analysis_prompt(resume_text, job_description)
        
        try:
            # Call local Mistral via Ollama
            response = ollama.chat(
                model=self.model,
                messages=[
                    {
                        'role': 'user',
                        'content': prompt
                    }
                ],
                format='json'  # Request JSON format response
            )
            
            # Parse the JSON response
            response_content = response['message']['content']
            analysis = json.loads(response_content)
            
            return {
                "status": "success",
                "analysis": analysis
            }
            
        except json.JSONDecodeError as e:
            return {
                "status": "error",
                "error": f"JSON parsing error: {str(e)}",
                "message": "Failed to parse AI response as JSON. The model may not have returned valid JSON."
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "message": "Failed to analyze resume. Make sure Ollama is running and the model is available."
            }
    
    def _build_analysis_prompt(self, resume_text: str, job_description: str) -> str:
        """Build comprehensive prompt for Mistral AI analysis"""
        
        prompt = f"""You are an expert resume analyst and ATS (Applicant Tracking System) specialist with deep knowledge of hiring practices.

Analyze the following resume and provide a comprehensive evaluation.

RESUME:
{resume_text}

JOB DESCRIPTION (if provided):
{job_description if job_description else "Not provided - perform general analysis"}

Please provide your analysis in the following JSON format:

{{
    "ats_score": {{
        "overall_score": <0-100>,
        "breakdown": {{
            "keyword_match": {{
                "score": <0-100>,
                "weight": "30%",
                "details": "Brief explanation of keyword matching quality"
            }},
            "formatting": {{
                "score": <0-100>,
                "weight": "25%",
                "details": "Assessment of ATS-friendly formatting"
            }},
            "completeness": {{
                "score": <0-100>,
                "weight": "20%",
                "details": "Evaluation of section completeness and detail"
            }},
            "experience_relevance": {{
                "score": <0-100>,
                "weight": "15%",
                "details": "Relevance of experience to requirements"
            }},
            "education_match": {{
                "score": <0-100>,
                "weight": "10%",
                "details": "Education alignment with requirements"
            }}
        }},
        "explanation": "Overall ATS score interpretation and key takeaway"
    }},
    "feedback": {{
        "strengths": ["strength 1", "strength 2", "strength 3", ...],
        "weaknesses": ["weakness 1", "weakness 2", "weakness 3", ...],
        "content_quality": {{
            "score": <0-10>,
            "comments": "Detailed assessment of content quality"
        }},
        "grammar_clarity": {{
            "score": <0-10>,
            "issues": ["specific grammar/clarity issue 1", "issue 2", ...]
        }},
        "impact_metrics": {{
            "has_quantifiable_achievements": <true/false>,
            "examples": ["example of good metric", "example of missing metric opportunity"]
        }}
    }},
    "keyword_analysis": {{
        "matched_keywords": ["keyword1", "keyword2", ...],
        "missing_keywords": ["missing1", "missing2", ...],
        "keyword_density": <percentage as number>,
        "optimal_density": "2-3%"
    }},
    "recommendations": [
        {{
            "priority": "high/medium/low",
            "category": "ATS/Content/Grammar/Formatting",
            "suggestion": "Specific, actionable recommendation"
        }}
    ],
    "section_analysis": {{
        "present_sections": ["section1", "section2", ...],
        "missing_sections": ["missing1", "missing2", ...],
        "section_quality": {{
            "section_name": "brief quality assessment"
        }}
    }}
}}

IMPORTANT SCORING GUIDELINES:

1. **ATS Scoring Factors (calculate weighted average for overall score)**:
   - Keyword Match (30%): Exact job title, technical skills, industry terms, soft skills from JD
   - Formatting (25%): Standard headers, simple layout, common fonts, no tables/graphics
   - Completeness (20%): All sections present, detailed experience, quantifiable metrics
   - Experience Relevance (15%): Years match requirement, industry fit, recent roles
   - Education Match (10%): Degree requirement, field of study, certifications

2. **Be Specific**: Provide concrete examples in feedback, not generic statements

3. **Prioritize**: Mark recommendations as high/medium/low based on impact on ATS score

4. **Keyword Density**: Count resume keywords vs total words, express as percentage

Provide ONLY the JSON response, no additional text."""

        return prompt
    
    def analyze_pdf(self, pdf_path: str, job_description: str = "") -> Dict:
        """
        Analyze resume directly from PDF file
        
        Args:
            pdf_path: Path to resume PDF
            job_description: Optional job description
            
        Returns:
            Analysis results dictionary
        """
        print(f"📄 Extracting text from PDF: {pdf_path}")
        resume_text = self.extract_text_from_pdf(pdf_path)
        
        print(f"📊 Analyzing resume with Mistral AI ({self.model})...")
        return self.analyze_resume(resume_text, job_description)
    
    def display_analysis(self, analysis: Dict):
        """
        Display analysis results in a formatted, readable way
        
        Args:
            analysis: Analysis results from analyze_resume()
        """
        if analysis["status"] != "success":
            print(f"\n❌ Analysis failed: {analysis.get('message', 'Unknown error')}")
            return
        
        data = analysis["analysis"]
        
        print("\n" + "="*90)
        print("📊 RESUME ANALYSIS REPORT")
        print("="*90)
        
        # ATS Score
        ats = data.get("ats_score", {})
        print(f"\n🎯 OVERALL ATS SCORE: {ats.get('overall_score', 0)}/100")
        print(f"   {ats.get('explanation', '')}")
        
        # Score Breakdown
        print("\n📈 ATS SCORE BREAKDOWN:")
        print("-" * 90)
        breakdown = ats.get("breakdown", {})
        for factor, details in breakdown.items():
            factor_name = factor.replace("_", " ").title()
            score = details.get("score", 0)
            weight = details.get("weight", "")
            explanation = details.get("details", "")
            print(f"  • {factor_name:25} {score:3}/100 (Weight: {weight:4}) - {explanation}")
        
        # Feedback
        feedback = data.get("feedback", {})
        print("\n✅ STRENGTHS:")
        for strength in feedback.get("strengths", [])[:5]:
            print(f"  • {strength}")
        
        print("\n⚠️  WEAKNESSES:")
        for weakness in feedback.get("weaknesses", [])[:5]:
            print(f"  • {weakness}")
        
        # Content Quality
        content = feedback.get("content_quality", {})
        print(f"\n📝 CONTENT QUALITY: {content.get('score', 0)}/10")
        print(f"   {content.get('comments', '')}")
        
        # Grammar & Clarity
        grammar = feedback.get("grammar_clarity", {})
        print(f"\n✍️  GRAMMAR & CLARITY: {grammar.get('score', 0)}/10")
        issues = grammar.get("issues", [])
        if issues:
            print("   Issues found:")
            for issue in issues[:3]:
                print(f"   • {issue}")
        else:
            print("   ✅ No issues found!")
        
        # Keywords
        keywords = data.get("keyword_analysis", {})
        print("\n🔑 KEYWORD ANALYSIS:")
        print(f"   Matched: {', '.join(keywords.get('matched_keywords', [])[:10])}")
        print(f"   Missing: {', '.join(keywords.get('missing_keywords', [])[:10])}")
        print(f"   Density: {keywords.get('keyword_density', 0)}% (Optimal: {keywords.get('optimal_density', '2-3%')})")
        
        # Recommendations
        print("\n💡 TOP RECOMMENDATIONS:")
        recommendations = data.get("recommendations", [])
        high_priority = [r for r in recommendations if r.get("priority") == "high"][:3]
        for i, rec in enumerate(high_priority, 1):
            print(f"  {i}. [{rec.get('category', 'General')}] {rec.get('suggestion', '')}")
        
        # Section Analysis
        sections = data.get("section_analysis", {})
        print("\n📋 SECTION ANALYSIS:")
        print(f"   Present: {', '.join(sections.get('present_sections', []))}")
        missing = sections.get('missing_sections', [])
        if missing:
            print(f"   Missing: {', '.join(missing)}")
        
        print("\n" + "="*90)


if __name__ == "__main__":
    # Quick test
    print("Resume Analyzer with Local Ollama initialized successfully!")
    print("Use: analyzer = ResumeAnalyzer() to create an instance")
    print("Then: analyzer.analyze_pdf('path/to/resume.pdf', 'job description')")
    print("\nMake sure Ollama is running: ollama serve")
    print("And that mistral model is pulled: ollama pull mistral")
