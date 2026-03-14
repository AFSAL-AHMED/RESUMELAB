"""
LinkedIn Profile Optimizer Dashboard - Enhanced
================================================
Phase 2: Includes headline generator, content tools, and resume sync

Features:
- Profile analysis (Phase 1)
- Headline generation with AI (Phase 2)  
- About section generator (Phase 2)
- Resume-to-LinkedIn sync (Phase 2)
- Keyword placement suggestions (Phase 2)
"""

import streamlit as st
from linkedin_optimizer import LinkedInOptimizer
from linkedin_content_generator import LinkedInContentGenerator
import json

# Page configuration
st.set_page_config(
    page_title="LinkedIn Profile Optimizer - Enhanced",
    page_icon="🔗",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #0077B5 0%, #00A0DC 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .score-display {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        font-size: 2rem;
        font-weight: bold;
    }
    .headline-card {
        background-color: #f8f9fa;
        border: 2px solid #e9ecef;
        border-radius: 8px;
        padding: 1.5rem;
        margin: 1rem 0;
        transition: all 0.3s;
    }
    .headline-card:hover {
        border-color: #0077B5;
        box-shadow: 0 4px 12px rgba(0,119,181,0.15);
    }
    .recommendation-box {
        background-color: #e8f5e9;
        border-left: 4px solid #4caf50;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 4px;
    }
    .issue-box {
        background-color: #fff3e0;
        border-left: 4px solid #ff9800;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 4px;
    }
    .keyword-box {
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 4px;
    }
    .premium-badge {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        color: white;
        padding: 0.25rem 0.5rem;
        border-radius: 4px;
        font-size: 0.75rem;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>🔗 Smart LinkedIn Profile Optimizer</h1>
    <p>Analyze, Optimize, and Generate AI-Powered Content for LinkedIn</p>
    <small>✨ Now with Headline Generator & Content Tools</small>
</div>
""", unsafe_allow_html=True)

# Load industries
@st.cache_data
def load_industries():
    try:
        with open('linkedin_keywords.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        return list(data['industries'].keys())
    except:
        return ["software_engineering", "data_science", "product_management"]

industries = load_industries()

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")
    
    selected_industry = st.selectbox(
        "Select Your Industry",
        options=[""] + industries,
        format_func=lambda x: x.replace('_', ' ').title() if x else "Select Industry"
    )
    
    st.markdown("---")
    
    ai_model = st.radio(
        "AI Model",
        options=["phi3:latest", "mistral:latest"],
        help="phi3 is faster, mistral is more accurate"
    )
    
    st.markdown("---")
    
    # Feature selector
    st.subheader("🎯 Tools")
    tool_mode = st.radio(
        "What would you like to do?",
        ["Analyze Profile", "Generate Headlines", "Generate About Section"],
        help="Phase 2 features!"
    )
    
    st.markdown("---")
    st.info("💡 **Tip:** Paste your entire LinkedIn profile for best results.")

# Main content
if tool_mode == "Analyze Profile":
    # PHASE 1: Profile Analysis
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📝 Paste Your LinkedIn Profile")
        
        use_sample = st.checkbox("Use sample profile for testing")
        
        if use_sample:
            profile_text = """John Doe - Software Developer at XYZ Company

About
I am a software developer with 3 years of experience.

Experience
Software Developer at XYZ Company
- Worked on web applications
- Fixed bugs and added features

Skills
Python, JavaScript, HTML, CSS, Git

Education
Bachelor of Technology in Computer Science
ABC University
2020"""
        else:
            profile_text = st.text_area(
                "Profile Content",
                height=300,
                placeholder="""Paste your complete LinkedIn profile here...""",
                help="Paste your complete LinkedIn profile here"
            )
        
        if st.button("🔍 Analyze Profile", type="primary", use_container_width=True):
            if not profile_text.strip():
                st.error("⚠️ Please paste your LinkedIn profile first!")
            else:
                with st.spinner("🤖 Analyzing your profile... This may take 10-30 seconds"):
                    try:
                        optimizer = LinkedInOptimizer(model=ai_model)
                        industry = selected_industry if selected_industry else None
                        result = optimizer.analyze_profile(profile_text, industry=industry)
                        
                        st.session_state['analysis_result'] = result
                        st.session_state['profile_text'] = profile_text
                        st.success("✅ Analysis complete!")
                        
                    except Exception as e:
                        st.error(f"❌ Error during analysis: {str(e)}")
                        st.info("💡 Make sure Ollama is running: `ollama serve`")
    
    with col2:
        st.subheader("📊 Quick Stats")
        
        if 'analysis_result' in st.session_state:
            result = st.session_state['analysis_result']
            score = result['overall_score']
            
            st.markdown(f"""
            <div class="score-display">
                {score}/100
            </div>
            """, unsafe_allow_html=True)
            
            if score >= 85:
                grade, color, message = "A", "green", "Excellent!"
            elif score >= 70:
                grade, color, message = "B", "blue", "Good"
            elif score >= 50:
                grade, color, message = "C", "orange", "Needs Work"
            else:
                grade, color, message = "D/F", "red", "Restructure"
            
            st.markdown(f"### Grade: :{color}[{grade}] - {message}")
            st.metric("Headline Score", f"{result['section_scores']['headline']}/100")
            st.metric("About Score", f"{result['section_scores']['about']}/100")
            st.metric("Experience Score", f"{result['section_scores']['experience']}/100")
        else:
            st.info("👆 Analyze your profile to see results")
    
    # Results section
    if 'analysis_result' in st.session_state:
        result = st.session_state['analysis_result']
        
        st.markdown("---")
        st.header("📈 Detailed Analysis")
        
        tab1, tab2, tab3, tab4 = st.tabs(["📊 Scores", "💡 Recommendations", "⚠️ Issues", "🔑 Keywords"])
        
        with tab1:
            st.subheader("Section Breakdown")
            for section, score in result['section_scores'].items():
                col_a, col_b = st.columns([3, 1])
                with col_a:
                    st.progress(score / 100)
                with col_b:
                    st.markdown(f"**{section.title()}**: {score}/100")
        
        with tab2:
            st.subheader("Top Recommendations")
            if result['recommendations']:
                for i, rec in enumerate(result['recommendations'], 1):
                    st.markdown(f"""
                    <div class="recommendation-box">
                        <strong>{i}.</strong> {rec}
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No specific recommendations - your profile looks good!")
        
        with tab3:
            st.subheader("Issues Found")
            issue_count = 0
            for section, issues in result['issues'].items():
                if issues:
                    st.markdown(f"**{section.upper()}**")
                    for issue in issues:
                        issue_count += 1
                        st.markdown(f"""
                        <div class="issue-box">
                            • {issue}
                        </div>
                        """, unsafe_allow_html=True)
            
            if issue_count == 0:
                st.success("✅ No major issues found!")
        
        with tab4:
            st.subheader("Keyword Analysis")
            if result.get('keyword_analysis'):
                kw = result['keyword_analysis']
                
                if kw.get('matched'):
                    st.markdown("**✅ Matched Keywords**")
                    st.success(", ".join(kw['matched'][:15]))
                
                if kw.get('missing'):
                    st.markdown("**❌ Missing High-Value Keywords**")
                    st.warning(", ".join(kw['missing'][:10]))
                    
                    # NEW: Keyword placement suggestions
                    st.markdown("**📍 Where to Add These Keywords:**")
                    st.info("""
                    - **Headline**: Add 2-3 keywords (e.g., Docker, AWS)
                    - **About**: Weave in 5-8 keywords naturally
                    - **Skills**: Add all missing keywords
                    - **Experience**: Mention 3-5 in bullet points
                    """)
                
                if kw.get('trending_missing'):
                    st.markdown("**🔥 Trending Keywords (Missing)**")
                    st.markdown(f"""
                    <div class="keyword-box">
                        {", ".join(kw['trending_missing'])}
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("Select an industry to see keyword analysis")

elif tool_mode == "Generate Headlines":
    # PHASE 2: Headline Generator
    st.header("✨ AI Headline Generator")
    st.markdown("Generate 5 different headline variants optimized for LinkedIn search visibility")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        current_headline = st.text_input(
            "Your Current Headline",
            placeholder="e.g., Software Developer at XYZ Company",
            help="Enter your current LinkedIn headline"
        )
        
        your_skills = st.text_input(
            "Your Top Skills (comma-separated)",
            placeholder="e.g., Python, AWS, Docker, React, Node.js",
            help="List your main skills"
        )
        
        your_experience = st.text_area(
            "Brief Experience Summary",
            placeholder="e.g., 5 years building cloud-native applications, led team of 4...",
            height=100,
            help="Briefly describe your experience"
        )
    
    with col2:
        st.info("""
        **💡 Headline Tips:**
        
        - Max 220 characters
        - Include top 2-3 skills
        - Add value proposition
        - Make it searchable
        - Show uniqueness
        """)
    
    if st.button("🎨 Generate Headlines", type="primary", use_container_width=True):
        if not current_headline or not your_skills:
            st.error("⚠️ Please fill in at least headline and skills!")
        else:
            with st.spinner("🤖 Generating 5 headline variants... This may take 15-30 seconds"):
                try:
                    generator = LinkedInContentGenerator(model=ai_model)
                    
                    # Prepare profile data
                    profile_data = {
                        'headline': current_headline,
                        'skills': your_skills,
                        'experience': your_experience,
                        'about': '',
                        'education': ''
                    }
                    
                    industry = selected_industry if selected_industry else None
                    headlines = generator.generate_headlines(
                        current_headline,
                        profile_data,
                        industry=industry,
                        count=5
                    )
                    
                    st.success(f"✅ Generated {len(headlines)} headline variants!")
                    
                    # Display each headline in a card
                    st.markdown("---")
                    st.subheader("📝 Your New Headlines")
                    
                    for i, h in enumerate(headlines, 1):
                        st.markdown(f"""
                        <div class="headline-card">
                            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                                <strong style="color: #0077B5;">Option {i}: {h['style']}</strong>
                                <span style="color: #666; font-size: 0.875rem;">{h['length']}/220 chars</span>
                            </div>
                            <p style="font-size: 1.1rem; margin: 0.5rem 0;">{h['headline']}</p>
                            <small style="color: #666;">💡 {h['explanation']}</small>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Copy button for each headline
                        st.button(
                            f"📋 Copy Headline #{i}",
                            key=f"copy_{i}",
                            help="Click to copy to clipboard"
                        )
                    
                    # Export all
                    st.markdown("---")
                    all_headlines_text = "\n\n".join([
                        f"Option {i}: {h['style']}\n{h['headline']}\n({h['length']} chars)\n{h['explanation']}"
                        for i, h in enumerate(headlines, 1)
                    ])
                    
                    st.download_button(
                        label="📥 Download All Headlines",
                        data=all_headlines_text,
                        file_name="linkedin_headlines.txt",
                        mime="text/plain"
                    )
                    
                except Exception as e:
                    st.error(f"❌ Error generating headlines: {str(e)}")
                    st.info("💡 Make sure Ollama is running: `ollama serve`")

elif tool_mode == "Generate About Section":
    # PHASE 2: About Section Generator
    st.header("✨ AI About Section Generator")
    st.markdown("Generate an optimized 'About' section from your experience and skills")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("**Provide Your Information:**")
        
        your_skills = st.text_input(
            "Your Top Skills",
            placeholder="Python, AWS, Docker, Leadership, Agile",
            help="List your main skills"
        )
        
        your_experience = st.text_area(
            "Your Experience & Achievements",
            placeholder="""Example:
- 5 years as software engineer
- Led team of 4 developers
- Built systems serving 1M+ users
- Improved deployment efficiency by 60%""",
            height=150,
            help="List your experience and achievements"
        )
        
        target_length = st.slider(
            "Target Length (characters)",
            min_value=300,
            max_value=1000,
            value=500,
            step=50,
            help="LinkedIn recommends 300-500 characters"
        )
    
    with col2:
        st.info("""
        **💡 About Section Tips:**
        
        - Use first person (I, my)
        - 300-500 chars is optimal
        - Include 5-8 keywords
        - Add 2-3 achievements
        - Show personality
        - End with call-to-action
        """)
    
    if st.button("🎨 Generate About Section", type="primary", use_container_width=True):
        if not your_skills or not your_experience:
            st.error("⚠️ Please provide skills and experience!")
        else:
            with st.spinner("🤖 Generating About section... This may take 20-40 seconds"):
                try:
                    generator = LinkedInContentGenerator(model=ai_model)
                    
                    profile_data = {
                        'headline': '',
                        'skills': your_skills,
                        'experience': your_experience,
                        'about': '',
                        'education': ''
                    }
                    
                    about_text = generator.generate_about_section(
                        profile_data,
                        target_length=target_length
                    )
                    
                    st.success(f"✅ Generated About section ({len(about_text)} characters)")
                    
                    st.markdown("---")
                    st.subheader("📝 Your Generated About Section")
                    
                    st.markdown(f"""
                    <div class="headline-card">
                        <p style="line-height: 1.6;">{about_text}</p>
                        <small style="color: #666;">Length: {len(about_text)} characters</small>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Editable text area
                    edited_about = st.text_area(
                        "Edit if needed:",
                        value=about_text,
                        height=200,
                        help="Make any changes you like"
                    )
                    
                    st.download_button(
                        label="📥 Download About Section",
                        data=edited_about,
                        file_name="linkedin_about_section.txt",
                        mime="text/plain"
                    )
                    
                except Exception as e:
                    st.error(f"❌ Error generating About section: {str(e)}")
                    st.info("💡 Make sure Ollama is running: `ollama serve`")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 2rem;">
    <p>🔗 Smart LinkedIn Profile Optimizer | Phase 2 - Enhanced Features</p>
    <p><small>✨ New: Headline Generator • About Section Generator • Content Tools</small></p>
</div>
""", unsafe_allow_html=True)
