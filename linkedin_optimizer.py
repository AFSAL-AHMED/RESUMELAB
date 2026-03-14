"""
LinkedIn Profile Optimizer - Core Analysis Engine
==================================================
AI-powered LinkedIn profile analysis with scoring, keyword optimization,
and actionable recommendations.

Features:
- Profile scoring (0-100) with weighted factors
- Section-by-section analysis
- Keyword gap detection
- AI-powered recommendations using Ollama
- Industry-specific optimization
"""

import json
import re
from typing import Dict, List, Optional, Tuple
import ollama


class LinkedInOptimizer:
    """
    LinkedIn profile analyzer and optimizer
    """
    
    def __init__(self, model: str = "phi3:latest"):
        """
        Initialize the LinkedIn Optimizer
        
        Args:
            model: Ollama model to use (default: phi3:latest)
                   Options: phi3:latest, mistral:latest
        """
        self.model = model
        
        # Load keyword database
        try:
            with open('linkedin_keywords.json', 'r', encoding='utf-8') as f:
                self.keywords_db = json.load(f)
        except FileNotFoundError:
            print("⚠️  Warning: linkedin_keywords.json not found. Using minimal keywords.")
            self.keywords_db = {"industries": {}}
        
        # Scoring weights (must sum to 100)
        self.weights = {
            "headline": 25,
            "about": 20,
            "experience": 20,
            "skills": 15,
            "education": 10,
            "completeness": 10
        }
    
    def parse_profile(self, profile_text: str) -> Dict[str, str]:
        """
        Parse LinkedIn profile text into sections
        
        Args:
            profile_text: Full LinkedIn profile as text
            
        Returns:
            Dictionary with sections: headline, about, experience, skills, education
        """
        sections = {
            "headline": "",
            "about": "",
            "experience": "",
            "skills": "",
            "education": ""
        }
        
        # Simple parsing logic (can be enhanced)
        lines = profile_text.strip().split('\n')
        current_section = None
        
        # First line is usually the name + headline
        if lines:
            sections["headline"] = lines[0].strip()
        
        # Look for section markers
        section_markers = {
            "about": ["about", "summary", "bio"],
            "experience": ["experience", "work", "employment"],
            "skills": ["skills", "expertise", "technologies"],
            "education": ["education", "degree", "university"]
        }
        
        for line in lines:
            line_lower = line.lower().strip()
            
            # Check if this line is a section header
            for section, markers in section_markers.items():
                if any(marker in line_lower for marker in markers):
                    current_section = section
                    break
            
            # Add content to current section
            if current_section and line.strip():
                sections[current_section] += line + "\n"
        
        return sections
    
    def score_headline(self, headline: str, industry: Optional[str] = None) -> Tuple[int, List[str]]:
        """
        Score headline quality (0-100)
        
        Criteria:
        - Length (optimal: 40-120 chars)
        - Contains keywords
        - Has value proposition
        - Not just job title + company
        
        Returns:
            (score, list of issues)
        """
        score = 100
        issues = []
        
        # Length check
        length = len(headline)
        if length < 20:
            score -= 30
            issues.append("Headline too short (< 20 characters)")
        elif length < 40:
            score -= 15
            issues.append("Headline could be longer for more impact")
        elif length > 120:
            score -= 10
            issues.append("Headline too long (> 120 characters)")
        
        # Generic check
        generic_patterns = [
            r"^[\w\s]+ at [\w\s]+$",  # Just "Title at Company"
            r"^student$",
            r"^professional$"
        ]
        
        if any(re.match(pattern, headline.lower()) for pattern in generic_patterns):
            score -= 20
            issues.append("Headline is too generic - add skills or value proposition")
        
        # Keyword check
        if industry and industry in self.keywords_db["industries"]:
            keywords = self.keywords_db["industries"][industry]["core_keywords"]
            if not any(keyword.lower() in headline.lower() for keyword in keywords[:10]):
                score -= 15
                issues.append("Missing relevant keywords in headline")
        
        # Value proposition check (contains action/impact words)
        value_words = ["helping", "building", "creating", "expert", "specialist", "passionate"]
        if not any(word in headline.lower() for word in value_words):
            score -= 10
            issues.append("Consider adding value proposition (what you offer/build)")
        
        return max(0, score), issues
    
    def score_about(self, about: str, industry: Optional[str] = None) -> Tuple[int, List[str]]:
        """
        Score About section quality (0-100)
        
        Criteria:
        - Length (optimal: 300-2000 chars)
        - Keyword density
        - Has first-person narrative
        - Contains achievements/metrics
        
        Returns:
            (score, list of issues)
        """
        score = 100
        issues = []
        
        # Length check
        length = len(about.strip())
        if length == 0:
            return 0, ["About section is empty - this is critical!"]
        elif length < 100:
            score -= 40
            issues.append("About section too short (< 100 characters)")
        elif length < 300:
            score -= 20
            issues.append("About section could be more detailed (aim for 300+ characters)")
        
        # First-person check
        if not any(word in about.lower() for word in ["i ", "my ", "i'm", "i've"]):
            score -= 15
            issues.append("Use first-person narrative (I, my) to make it personal")
        
        # Metrics/achievements check
        has_metrics = any(indicator in about for indicator in self.keywords_db.get("common_sections", {}).get("metrics_indicators", ["%", "$"]))
        if not has_metrics:
            score -= 15
            issues.append("Add quantifiable achievements (%, $, numbers)")
        
        # Keyword density
        if industry and industry in self.keywords_db["industries"]:
            keywords = self.keywords_db["industries"][industry]["core_keywords"]
            keyword_count = sum(1 for keyword in keywords if keyword.lower() in about.lower())
            
            if keyword_count < 3:
                score -= 20
                issues.append(f"Low keyword count ({keyword_count}/20+) - add more relevant skills")
        
        return max(0, score), issues
    
    def score_experience(self, experience: str) -> Tuple[int, List[str]]:
        """
        Score Experience section quality (0-100)
        
        Criteria:
        - Has job titles and companies
        - Uses action verbs
        - Contains metrics
        - Well-structured
        
        Returns:
            (score, list of issues)
        """
        score = 100
        issues = []
        
        if not experience.strip():
            return 0, ["Experience section is empty"]
        
        # Action verbs check
        action_verbs = self.keywords_db.get("common_sections", {}).get("action_verbs", [])
        action_verb_count = sum(1 for verb in action_verbs if verb.lower() in experience.lower())
        
        if action_verb_count < 3:
            score -= 20
            issues.append("Use more action verbs (Led, Built, Developed, etc.)")
        
        # Metrics check
        metrics = self.keywords_db.get("common_sections", {}).get("metrics_indicators", [])
        has_metrics = any(metric in experience for metric in metrics)
        
        if not has_metrics:
            score -= 25
            issues.append("Add quantifiable achievements (%, growth, revenue, users)")
        
        # Length check
        if len(experience) < 200:
            score -= 15
            issues.append("Experience section seems brief - add more details")
        
        return max(0, score), issues
    
    def score_skills(self, skills: str, industry: Optional[str] = None) -> Tuple[int, List[str]]:
        """
        Score Skills section (0-100)
        
        Criteria:
        - Number of skills (optimal: 20-50)
        - Relevant to industry
        - Mix of technical and soft skills
        
        Returns:
            (score, list of issues)
        """
        score = 100
        issues = []
        
        if not skills.strip():
            return 0, ["Skills section is empty - add at least 10 skills"]
        
        # Count skills (rough estimate by commas/newlines)
        skill_count = len(re.split(r'[,\n]', skills))
        
        if skill_count < 5:
            score -= 40
            issues.append(f"Too few skills listed ({skill_count}) - aim for 20-50")
        elif skill_count < 10:
            score -= 20
            issues.append(f"Add more skills ({skill_count}/20+)")
        
        # Industry relevance check
        if industry and industry in self.keywords_db["industries"]:
            industry_keywords = self.keywords_db["industries"][industry]["core_keywords"]
            matched_skills = sum(1 for keyword in industry_keywords if keyword.lower() in skills.lower())
            
            if matched_skills < 5:
                score -= 20
                issues.append(f"Add more industry-relevant skills ({matched_skills}/10+)")
        
        return max(0, score), issues
    
    def score_education(self, education: str) -> Tuple[int, List[str]]:
        """
        Score Education section (0-100)
        
        Criteria:
        - Has degree and institution
        - Field of study mentioned
        - Year/duration included
        
        Returns:
            (score, list of issues)
        """
        score = 100
        issues = []
        
        if not education.strip():
            return 50, ["Education section missing - add your degree and institution"]
        
        # Check for degree keywords
        degree_keywords = ["bachelor", "master", "phd", "b.tech", "m.tech", "mba", "degree", "diploma"]
        has_degree = any(keyword in education.lower() for keyword in degree_keywords)
        
        if not has_degree:
            score -= 30
            issues.append("Mention your degree type (Bachelor's, Master's, etc.)")
        
        # Check for year
        if not re.search(r'\b(19|20)\d{2}\b', education):
            score -= 15
            issues.append("Add graduation year or study duration")
        
        return max(0, score), issues
    
    def calculate_completeness(self, sections: Dict[str, str]) -> Tuple[int, List[str]]:
        """
        Calculate profile completeness (0-100)
        
        Returns:
            (score, list of missing sections)
        """
        required_sections = ["headline", "about", "experience", "skills", "education"]
        filled_sections = sum(1 for section in required_sections if sections.get(section, "").strip())
        
        score = int((filled_sections / len(required_sections)) * 100)
        missing = [section for section in required_sections if not sections.get(section, "").strip()]
        
        issues = []
        if missing:
            issues.append(f"Missing sections: {', '.join(missing)}")
        
        return score, issues
    
    def calculate_overall_score(self, section_scores: Dict[str, int]) -> int:
        """
        Calculate weighted overall score (0-100)
        
        Args:
            section_scores: Dictionary of section scores
            
        Returns:
            Overall weighted score
        """
        total = 0
        for section, weight in self.weights.items():
            total += section_scores.get(section, 0) * (weight / 100)
        
        return int(total)
    
    def find_keyword_gaps(self, profile_text: str, industry: str) -> Dict[str, List[str]]:
        """
        Find missing keywords for a given industry
        
        Returns:
            Dictionary with matched and missing keywords
        """
        if industry not in self.keywords_db["industries"]:
            return {"matched": [], "missing": [], "trending_missing": []}
        
        industry_data = self.keywords_db["industries"][industry]
        profile_lower = profile_text.lower()
        
        # Check core keywords
        core_keywords = industry_data["core_keywords"]
        matched = [kw for kw in core_keywords if kw.lower() in profile_lower]
        missing = [kw for kw in core_keywords if kw.lower() not in profile_lower]
        
        # Check trending keywords
        trending = industry_data.get("trending_keywords", [])
        trending_missing = [kw for kw in trending if kw.lower() not in profile_lower]
        
        return {
            "matched": matched[:15],  # Top 15
            "missing": missing[:10],  # Top 10 missing
            "trending_missing": trending_missing[:5]  # Top 5 trending
        }
    
    def analyze_profile(self, profile_text: str, industry: Optional[str] = None) -> Dict:
        """
        Perform complete LinkedIn profile analysis
        
        Args:
            profile_text: Full LinkedIn profile as text
            industry: Industry category (software_engineering, data_science, etc.)
            
        Returns:
            Analysis results with scores, issues, and recommendations
        """
        # Parse profile into sections
        sections = self.parse_profile(profile_text)
        
        # Score each section
        headline_score, headline_issues = self.score_headline(sections["headline"], industry)
        about_score, about_issues = self.score_about(sections["about"], industry)
        experience_score, experience_issues = self.score_experience(sections["experience"])
        skills_score, skills_issues = self.score_skills(sections["skills"], industry)
        education_score, education_issues = self.score_education(sections["education"])
        completeness_score, completeness_issues = self.calculate_completeness(sections)
        
        # Calculate overall score
        section_scores = {
            "headline": headline_score,
            "about": about_score,
            "experience": experience_score,
            "skills": skills_score,
            "education": education_score,
            "completeness": completeness_score
        }
        
        overall_score = self.calculate_overall_score(section_scores)
        
        # Keyword analysis
        keyword_gaps = {}
        if industry:
            keyword_gaps = self.find_keyword_gaps(profile_text, industry)
        
        # Generate AI recommendations
        ai_recommendations = self._generate_ai_recommendations(
            sections, section_scores, overall_score, industry
        )
        
        # Compile all issues
        all_issues = {
            "headline": headline_issues,
            "about": about_issues,
            "experience": experience_issues,
            "skills": skills_issues,
            "education": education_issues,
            "completeness": completeness_issues
        }
        
        return {
            "overall_score": overall_score,
            "section_scores": section_scores,
            "sections": sections,
            "issues": all_issues,
            "keyword_analysis": keyword_gaps,
            "recommendations": ai_recommendations,
            "industry": industry or "general"
        }
    
    def _generate_ai_recommendations(
        self, 
        sections: Dict[str, str], 
        scores: Dict[str, int], 
        overall_score: int,
        industry: Optional[str]
    ) -> List[str]:
        """
        Generate AI-powered recommendations using Ollama
        
        Returns:
            List of top 5 actionable recommendations
        """
        # Find lowest scoring sections
        sorted_scores = sorted(scores.items(), key=lambda x: x[1])
        weak_sections = [section for section, score in sorted_scores if score < 70]
        
        # Build prompt for AI
        prompt = f"""You are a LinkedIn optimization expert. Analyze this profile and provide 3-5 concise, actionable recommendations.

Profile Scores:
- Overall: {overall_score}/100
- Headline: {scores['headline']}/100
- About: {scores['about']}/100
- Experience: {scores['experience']}/100
- Skills: {scores['skills']}/100

Weak Areas: {', '.join(weak_sections) if weak_sections else 'None'}
Industry: {industry or 'General'}

Profile Content:
Headline: {sections['headline'][:200]}
About: {sections['about'][:300]}

Provide 3-5 recommendations in this format:
1. [Section] - [Specific action]
2. [Section] - [Specific action]
...

Keep each recommendation under 100 characters. Be specific and actionable."""

        try:
            response = ollama.generate(model=self.model, prompt=prompt)
            recommendations_text = response['response'].strip()
            
            # Parse recommendations
            recommendations = []
            for line in recommendations_text.split('\n'):
                line = line.strip()
                if line and (line[0].isdigit() or line.startswith('-') or line.startswith('•')):
                    # Remove numbering
                    clean_line = re.sub(r'^[\d\.\-•]\s*', '', line)
                    if clean_line:
                        recommendations.append(clean_line)
            
            return recommendations[:5]  # Top 5
            
        except Exception as e:
            print(f"⚠️  AI recommendation generation failed: {e}")
            # Fallback to rule-based recommendations
            return self._fallback_recommendations(weak_sections)
    
    def _fallback_recommendations(self, weak_sections: List[str]) -> List[str]:
        """
        Fallback recommendations when AI fails
        """
        recommendations = []
        
        if "headline" in weak_sections:
            recommendations.append("Headline - Add your top 3 skills and value proposition")
        if "about" in weak_sections:
            recommendations.append("About - Expand to 300+ words with achievements and metrics")
        if "experience" in weak_sections:
            recommendations.append("Experience - Add quantifiable achievements (%, $, growth)")
        if "skills" in weak_sections:
            recommendations.append("Skills - Add 20+ relevant skills from your industry")
        if "education" in weak_sections:
            recommendations.append("Education - Include degree, institution, and graduation year")
        
        if not recommendations:
            recommendations.append("Profile looks good! Focus on adding metrics and achievements")
        
        return recommendations[:5]
    
    def display_analysis(self, analysis: Dict) -> None:
        """
        Display analysis results in a formatted way
        
        Args:
            analysis: Analysis results from analyze_profile()
        """
        print("\n" + "=" * 80)
        print("📊 LINKEDIN PROFILE ANALYSIS REPORT")
        print("=" * 80)
        
        # Overall score
        score = analysis["overall_score"]
        print(f"\n🎯 OVERALL SCORE: {score}/100")
        
        # Score interpretation
        if score >= 85:
            print("   Grade: A - Excellent! Your profile is highly optimized")
        elif score >= 70:
            print("   Grade: B - Good, but room for improvement")
        elif score >= 50:
            print("   Grade: C - Needs significant optimization")
        else:
            print("   Grade: D/F - Major restructuring required")
        
        # Section breakdown
        print(f"\n📈 SECTION SCORES:")
        print("-" * 80)
        for section, score_val in analysis["section_scores"].items():
            bar_length = int(score_val / 5)
            bar = "█" * bar_length + "░" * (20 - bar_length)
            print(f"  {section.capitalize():15} {score_val:3d}/100  {bar}")
        
        # Issues
        print(f"\n⚠️  ISSUES FOUND:")
        print("-" * 80)
        issue_count = 0
        for section, issues in analysis["issues"].items():
            for issue in issues:
                issue_count += 1
                print(f"  • [{section.upper()}] {issue}")
        
        if issue_count == 0:
            print("  ✅ No major issues found!")
        
        # Keyword analysis
        if analysis["keyword_analysis"]:
            kw = analysis["keyword_analysis"]
            print(f"\n🔑 KEYWORD ANALYSIS:")
            print("-" * 80)
            print(f"  ✅ Matched Keywords ({len(kw['matched'])}): {', '.join(kw['matched'][:10])}")
            if kw['missing']:
                print(f"  ❌ Missing Keywords ({len(kw['missing'])}): {', '.join(kw['missing'][:10])}")
            if kw.get('trending_missing'):
                print(f"  🔥 Trending (Missing): {', '.join(kw['trending_missing'])}")
        
        # AI Recommendations
        print(f"\n💡 TOP RECOMMENDATIONS:")
        print("-" * 80)
        for i, rec in enumerate(analysis["recommendations"], 1):
            print(f"  {i}. {rec}")
        
        print("\n" + "=" * 80)


if __name__ == "__main__":
    # Quick test
    print("LinkedIn Optimizer initialized successfully!")
    print("Usage:")
    print("  optimizer = LinkedInOptimizer()")
    print("  result = optimizer.analyze_profile(profile_text, industry='software_engineering')")
    print("  optimizer.display_analysis(result)")
