"""
LinkedIn Content Generator
===========================
AI-powered content generation for LinkedIn profiles

Features:
- Headline generation (5+ variants with different styles)
- About section generator from resume data
- Resume-to-LinkedIn content converter
- Keyword placement suggestions
- Character optimization
"""

import ollama
import re
from typing import Dict, List, Optional, Tuple


class LinkedInContentGenerator:
    """
    Generate optimized LinkedIn content using AI
    """
    
    def __init__(self, model: str = "phi3:latest"):
        """
        Initialize the content generator
        
        Args:
            model: Ollama model to use
        """
        self.model = model
        self.headline_max_length = 220  # LinkedIn limit
    
    def generate_headlines(
        self, 
        current_headline: str,
        profile_data: Dict[str, str],
        industry: Optional[str] = None,
        count: int = 5
    ) -> List[Dict[str, str]]:
        """
        Generate multiple headline variants using AI
        
        Args:
            current_headline: User's current headline
            profile_data: Full profile sections
            industry: Industry category
            count: Number of variants to generate
            
        Returns:
            List of dictionaries with 'style', 'headline', 'length', 'explanation'
        """
        # Extract key info
        skills = self._extract_skills(profile_data)
        experience_summary = self._extract_experience_summary(profile_data)
        
        # Build AI prompt
        prompt = f"""You are a LinkedIn expert. Generate {count} different headline variants for this professional.

Current headline: {current_headline}
Industry: {industry or 'General'}
Top skills: {', '.join(skills[:8])}
Experience: {experience_summary}

Generate {count} headlines in these styles:
1. PROFESSIONAL - Traditional, clear, keyword-rich
2. CREATIVE - Engaging, shows personality
3. MINIMAL - Short, impactful, clean
4. ACHIEVEMENT - Highlights accomplishments
5. KEYWORD_RICH - Maximum searchability

Rules:
- Keep under 220 characters (LinkedIn limit)
- Include top 2-3 skills
- Add value proposition when possible
- Make each truly different in style

Format each as:
STYLE: [style name]
HEADLINE: [the headline]
WHY: [1 sentence explanation]
---

Generate now:"""

        try:
            response = ollama.generate(model=self.model, prompt=prompt)
            headlines = self._parse_headline_response(response['response'])
            
            # Ensure we have at least some headlines
            if len(headlines) < 3:
                headlines.extend(self._fallback_headlines(current_headline, skills, experience_summary))
            
            return headlines[:count]
            
        except Exception as e:
            print(f"⚠️  AI headline generation failed: {e}")
            return self._fallback_headlines(current_headline, skills, experience_summary)
    
    def _parse_headline_response(self, response_text: str) -> List[Dict[str, str]]:
        """Parse AI response into structured headlines"""
        headlines = []
        blocks = response_text.split('---')
        
        for block in blocks:
            if 'HEADLINE:' in block:
                style_match = re.search(r'STYLE:\s*(.+)', block)
                headline_match = re.search(r'HEADLINE:\s*(.+)', block)
                why_match = re.search(r'WHY:\s*(.+)', block)
                
                if headline_match:
                    headline_text = headline_match.group(1).strip()
                    # Remove quotes if present
                    headline_text = headline_text.strip('"\'')
                    
                    if len(headline_text) <= self.headline_max_length:
                        headlines.append({
                            'style': style_match.group(1).strip() if style_match else 'Generated',
                            'headline': headline_text,
                            'length': len(headline_text),
                            'explanation': why_match.group(1).strip() if why_match else 'AI-generated headline'
                        })
        
        return headlines
    
    def _fallback_headlines(
        self, 
        current_headline: str, 
        skills: List[str], 
        experience: str
    ) -> List[Dict[str, str]]:
        """Generate fallback headlines when AI fails"""
        # Extract name and company if possible
        parts = current_headline.split(' at ')
        name_title = parts[0] if parts else current_headline
        
        headlines = []
        
        # Professional style
        if skills:
            headlines.append({
                'style': 'PROFESSIONAL',
                'headline': f"{name_title} | {' | '.join(skills[:3])}",
                'length': len(f"{name_title} | {' | '.join(skills[:3])}"),
                'explanation': 'Clear professional identity with key skills'
            })
        
        # Keyword-rich style
        if len(skills) >= 5:
            headlines.append({
                'style': 'KEYWORD_RICH',
                'headline': f"{name_title} • {' • '.join(skills[:5])}",
                'length': len(f"{name_title} • {' • '.join(skills[:5])}"),
                'explanation': 'Maximizes keyword searchability'
            })
        
        # Achievement style
        headlines.append({
            'style': 'ACHIEVEMENT',
            'headline': f"{name_title} | Building Solutions That Scale",
            'length': len(f"{name_title} | Building Solutions That Scale"),
            'explanation': 'Focuses on value and impact'
        })
        
        return headlines
    
    def _extract_skills(self, profile_data: Dict[str, str]) -> List[str]:
        """Extract skills from profile"""
        skills_text = profile_data.get('skills', '')
        # Split by common delimiters
        skills = re.split(r'[,\n]', skills_text)
        return [s.strip() for s in skills if s.strip()][:15]
    
    def _extract_experience_summary(self, profile_data: Dict[str, str]) -> str:
        """Create brief experience summary"""
        experience = profile_data.get('experience', '')
        # Get first 200 chars as summary
        return experience[:200].strip() + "..." if len(experience) > 200 else experience
    
    def generate_about_section(
        self,
        profile_data: Dict[str, str],
        resume_data: Optional[Dict] = None,
        target_length: int = 500
    ) -> str:
        """
        Generate optimized About section from profile/resume data
        
        Args:
            profile_data: Current LinkedIn sections
            resume_data: Resume information (optional)
            target_length: Target character count
            
        Returns:
            Generated About section text
        """
        current_about = profile_data.get('about', '')
        skills = self._extract_skills(profile_data)
        experience = profile_data.get('experience', '')
        
        # Build prompt
        prompt = f"""You are a LinkedIn expert. Write an engaging 'About' section for this professional.

Current About: {current_about[:200]}
Key Skills: {', '.join(skills[:10])}
Experience summary: {experience[:300]}

Requirements:
- Write in FIRST PERSON (I, my, I'm)
- Target length: {target_length} characters
- Include 2-3 quantifiable achievements if possible
- Weave in 5-8 keywords naturally
- Structure: Hook → Experience → Skills → What I offer
- Professional but personable tone
- End with what you're looking for or passionate about

Write the About section now:"""

        try:
            response = ollama.generate(model=self.model, prompt=prompt)
            about_text = response['response'].strip()
            
            # Remove any meta text
            about_text = re.sub(r'^(Here\'s|Here is).*?:\s*', '', about_text, flags=re.IGNORECASE)
            about_text = about_text.strip('"\'')
            
            return about_text
            
        except Exception as e:
            print(f"⚠️  AI About generation failed: {e}")
            return self._fallback_about(current_about, skills, target_length)
    
    def _fallback_about(self, current: str, skills: List[str], length: int) -> str:
        """Generate fallback About section"""
        if len(current) >= length * 0.8:
            return current
        
        template = f"""I'm a professional with expertise in {', '.join(skills[:3])}.

With experience in {skills[3] if len(skills) > 3 else 'my field'}, I specialize in delivering high-quality solutions that drive results. My approach combines technical excellence with strong collaboration skills.

I'm passionate about continuous learning and staying current with industry trends. I enjoy tackling complex challenges and building solutions that make a real impact.

Currently focused on {skills[0] if skills else 'expanding my expertise'} and open to connecting with like-minded professionals."""
        
        return template
    
    def convert_resume_to_linkedin(
        self,
        resume_data: Dict[str, str]
    ) -> Dict[str, str]:
        """
        Convert resume data to LinkedIn-ready format
        
        Args:
            resume_data: Dictionary with resume sections
            
        Returns:
            Dictionary with LinkedIn-formatted sections
        """
        linkedin_data = {}
        
        # Headline from resume
        name = resume_data.get('name', '')
        title = resume_data.get('title', '')
        skills = resume_data.get('skills', '').split(',')[:3]
        
        if name and title:
            linkedin_data['headline'] = f"{name} - {title}"
            if skills:
                linkedin_data['headline'] += f" | {' | '.join([s.strip() for s in skills])}"
        
        # About from summary/objective
        summary = resume_data.get('summary', '')
        if summary:
            # Expand resume bullet points to paragraphs
            linkedin_data['about'] = self._expand_to_paragraph(summary)
        
        # Experience - convert bullets to narrative
        experience = resume_data.get('experience', '')
        if experience:
            linkedin_data['experience'] = self._convert_experience_bullets(experience)
        
        # Skills - direct copy with formatting
        if 'skills' in resume_data:
            linkedin_data['skills'] = resume_data['skills']
        
        # Education - direct copy
        if 'education' in resume_data:
            linkedin_data['education'] = resume_data['education']
        
        return linkedin_data
    
    def _expand_to_paragraph(self, bullet_text: str) -> str:
        """Convert resume bullets to LinkedIn paragraph style"""
        # Split bullets
        bullets = [b.strip('•-* \t') for b in bullet_text.split('\n') if b.strip()]
        
        # Join with connecting words
        connectors = ['Additionally, ', 'Furthermore, ', 'I also ', '']
        paragraphs = []
        
        for i, bullet in enumerate(bullets):
            if bullet:
                connector = connectors[min(i, len(connectors)-1)]
                paragraphs.append(connector + bullet if connector else bullet)
        
        return ' '.join(paragraphs)
    
    def _convert_experience_bullets(self, experience: str) -> str:
        """Convert resume experience bullets to LinkedIn style"""
        # This is simplified - in practice, we'd parse each job
        return self._expand_to_paragraph(experience)
    
    def suggest_keyword_placement(
        self,
        profile_data: Dict[str, str],
        missing_keywords: List[str]
    ) -> Dict[str, List[str]]:
        """
        Suggest where to add missing keywords
        
        Args:
            profile_data: Current profile sections
            missing_keywords: List of keywords to add
            
        Returns:
            Dictionary mapping section → list of keywords to add there
        """
        suggestions = {
            'headline': [],
            'about': [],
            'skills': [],
            'experience': []
        }
        
        # High-priority keywords go in headline (2-3 max)
        suggestions['headline'] = missing_keywords[:3]
        
        # Technical keywords go in skills
        suggestions['skills'] = missing_keywords
        
        # Narrative keywords go in about (5-8)
        suggestions['about'] = missing_keywords[:8]
        
        # All keywords can be naturally woven into experience
        suggestions['experience'] = missing_keywords[:5]
        
        return suggestions
    
    def optimize_headline_length(self, headline: str) -> Tuple[str, int, str]:
        """
        Optimize headline to fit LinkedIn's 220 character limit
        
        Returns:
            (optimized_headline, character_count, status)
        """
        length = len(headline)
        
        if length <= self.headline_max_length:
            return headline, length, "✅ Perfect length"
        
        # Try to truncate intelligently
        if ' | ' in headline:
            parts = headline.split(' | ')
            # Remove last part until it fits
            while len(' | '.join(parts)) > self.headline_max_length and len(parts) > 1:
                parts.pop()
            optimized = ' | '.join(parts)
            return optimized, len(optimized), "⚠️ Truncated to fit"
        
        # Simple truncation
        optimized = headline[:self.headline_max_length-3] + "..."
        return optimized, len(optimized), "⚠️ Truncated"
    
    def generate_connection_message(
        self,
        target_name: str,
        target_company: str,
        target_role: str,
        your_background: str
    ) -> str:
        """
        Generate personalized connection request message
        
        Args:
            target_name: Person to connect with
            target_company: Their company
            target_role: Their role
            your_background: Brief background about you
            
        Returns:
            Connection message (max 300 chars)
        """
        prompt = f"""Write a personalized LinkedIn connection request message.

Connecting with: {target_name}
Their role: {target_role} at {target_company}
Your background: {your_background}

Requirements:
- Max 300 characters (LinkedIn limit)
- Professional and genuine
- Mention specific reason for connecting
- No generic phrases like "I'd like to add you to my network"
- Be concise and respectful

Write the message:"""

        try:
            response = ollama.generate(model=self.model, prompt=prompt)
            message = response['response'].strip()
            message = message.strip('"\'')
            
            # Ensure it fits
            if len(message) > 300:
                message = message[:297] + "..."
            
            return message
            
        except Exception as e:
            # Fallback message
            return f"Hi {target_name}, I noticed you're working in {target_role} at {target_company}. I'd love to connect and learn from your experience in the field."[:300]


if __name__ == "__main__":
    # Quick test
    print("LinkedIn Content Generator initialized!")
    print("Usage:")
    print("  generator = LinkedInContentGenerator()")
    print("  headlines = generator.generate_headlines(current, profile_data, industry)")
    print("  about = generator.generate_about_section(profile_data)")
