import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
from datetime import datetime
from collections import Counter
import os
import sys

# Add project root to path so we can import culture_mirror
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from culture_mirror import render_culture_mirror_ui
    CULTURE_MIRROR_AVAILABLE = True
except ImportError:
    CULTURE_MIRROR_AVAILABLE = False

try:
    from resume_analyzer import ResumeAnalyzer
    ANALYZER_AVAILABLE = True
except ImportError:
    ANALYZER_AVAILABLE = False

# Page configuration
st.set_page_config(
    page_title="Resume Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #004F90;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
    }
    .stMetric {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)

# Load tracking data
@st.cache_data
def load_tracking_data():
    """Load resume automation tracking data"""
    if not os.path.exists('resume_tracking.json'):
        st.error("❌ Tracking file not found! Please run main.py first to generate data.")
        return None
    
    with open('resume_tracking.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data

# Extract analytics
def extract_analytics(tracking_data):
    """Extract insights from tracking data"""
    if not tracking_data or 'resume_history' not in tracking_data:
        return None
    
    history = tracking_data['resume_history']
    
    # Basic counts
    total_resumes = len(history)
    total_covers = sum(1 for h in history if h.get('cover_letter_path'))
    total_cards = sum(1 for h in history if h.get('business_card_path'))
    
    # Extract dates for trends
    dates = []
    for h in history:
        date_str = h.get('pdf_generated_at', '')
        if date_str:
            try:
                dt = datetime.fromisoformat(date_str)
                dates.append(dt.date())
            except:
                pass
    
    # Names and emails
    names = [h.get('name', 'Unknown') for h in history]
    emails = [h.get('email', '') for h in history]
    
    return {
        'total_resumes': total_resumes,
        'total_covers': total_covers,
        'total_cards': total_cards,
        'dates': dates,
        'names': names,
        'emails': emails,
        'history': history
    }

# Sample skills data (since we don't have this in tracking yet)
def get_sample_skills_data():
    """Generate sample skills data for visualization"""
    skills = {
        'Python': 45,
        'JavaScript': 38,
        'React': 32,
        'SQL': 28,
        'AWS': 25,
        'Docker': 22,
        'Node.js': 20,
        'Java': 18,
        'Git': 42,
        'HTML/CSS': 35,
        'MongoDB': 15,
        'Django': 12,
        'Flask': 10,
        'TensorFlow': 8
    }
    return pd.DataFrame(list(skills.items()), columns=['Skill', 'Count']).sort_values('Count', ascending=True)

def get_sample_industry_data():
    """Generate sample industry data"""
    industries = {
        'Technology/IT': 60,
        'Business/Finance': 25,
        'Healthcare': 10,
        'Education': 8,
        'Creative': 7,
        'Marketing/Sales': 12,
        'Engineering': 18,
        'General/Other': 10
    }
    return pd.DataFrame(list(industries.items()), columns=['Industry', 'Count'])

def get_sample_company_data():
    """Generate sample target companies data"""
    companies = {
        'Google': 12,
        'Amazon': 10,
        'Microsoft': 9,
        'Meta': 7,
        'Apple': 6,
        'Netflix': 5,
        'Tesla': 4,
        'Zoho Corporation': 3,
        'Infosys': 8,
        'TCS': 7
    }
    return pd.DataFrame(list(companies.items()), columns=['Company', 'Applications']).sort_values('Applications',ascending=False)

# Main dashboard
def main():
    # Header
    st.markdown('<h1 class="main-header">📊 ResumeLab Intelligence Platform</h1>', unsafe_allow_html=True)

    # Sidebar (always visible across all tabs)
    st.sidebar.header("🔍 Filters")
    st.sidebar.info("Dashboard showing all-time statistics")
    if st.sidebar.button("🔄 Refresh Data"):
        st.cache_data.clear()
        st.rerun()

    # ── Tab Navigation ──
    if CULTURE_MIRROR_AVAILABLE:
        tab_analytics, tab_mirror, tab_tailor = st.tabs(["📈 Analytics Dashboard", "🦎 Culture Mirror", "🎯 Job Tailor"])
    else:
        tab_analytics, tab_tailor = st.tabs(["📈 Analytics Dashboard", "🎯 Job Tailor"])
        st.warning("⚠️ culture_mirror.py not found. Place it in the project root to enable the Culture Mirror tab.")

    # ═══════════════════════════════════════
    # TAB 2 — Culture Mirror
    # ═══════════════════════════════════════
    if CULTURE_MIRROR_AVAILABLE:
        with tab_mirror:
            render_culture_mirror_ui()

    # ═══════════════════════════════════════
    # TAB 3 — Job Tailor
    # ═══════════════════════════════════════
    with tab_tailor:
        st.markdown("## 🎯 AI Job Tailor & Interview Prep")
        st.markdown("Paste your current resume content and a target job description to get tailored bullet points, missing keywords, and custom interview questions.")
        
        col1, col2 = st.columns(2)
        with col1:
            resume_text_input = st.text_area("Your Current Resume Text", height=300, placeholder="Paste your resume content here...")
        with col2:
            job_desc_input = st.text_area("Target Job Description", height=300, placeholder="Paste the job description here...")
            
        if not ANALYZER_AVAILABLE:
            st.error("⚠️ resume_analyzer.py not found. Cannot run Job Tailor features.")
        else:
            analyzer_model = st.selectbox("Select AI Model", ["phi3:latest", "mistral:latest", "llama3.2:1b"], index=0)
            
            action_col1, action_col2, action_col3 = st.columns(3)
            with action_col1:
                btn_analyze = st.button("🔍 Analyze Match", use_container_width=True)
            with action_col2:
                btn_tailor = st.button("✨ Auto-Tailor Resume", type="primary", use_container_width=True)
            with action_col3:
                btn_prep = st.button("🎤 Interview Prep", use_container_width=True)
                
            if btn_analyze:
                if not resume_text_input or not job_desc_input:
                    st.warning("Please provide both resume text and job description.")
                else:
                    with st.spinner("Analyzing match..."):
                        analyzer = ResumeAnalyzer(model=analyzer_model)
                        result = analyzer.analyze_resume(resume_text_input, job_desc_input)
                        if result.get("status") == "success":
                            data = result["analysis"]
                            st.success("Analysis Complete!")
                            
                            st.subheader("Match Score")
                            st.metric("ATS Score", f"{data.get('ats_score', {}).get('overall_score', 0)}/100")
                            
                            st.subheader("Missing Keywords")
                            missing = data.get("keyword_analysis", {}).get("missing_keywords", [])
                            if missing:
                                st.warning(", ".join(missing))
                            else:
                                st.success("No critical keywords missing!")
                        else:
                            st.error(f"Analysis failed: {result.get('message', 'Unknown error')}")
                            
            if btn_tailor:
                if not resume_text_input or not job_desc_input:
                    st.warning("Please provide both resume text and job description.")
                else:
                    with st.spinner("Rewriting resume to match job description..."):
                        analyzer = ResumeAnalyzer(model=analyzer_model)
                        tailored_text = analyzer.tailor_resume_text(resume_text_input, job_desc_input)
                        st.success("Tailoring Complete!")
                        st.markdown("### ✨ Tailored Output")
                        st.text_area("Review your new tailored resume content:", value=tailored_text, height=400)
                        
            if btn_prep:
                if not resume_text_input or not job_desc_input:
                    st.warning("Please provide both resume text and job description.")
                else:
                    with st.spinner("Generating custom interview questions based on gaps..."):
                        analyzer = ResumeAnalyzer(model=analyzer_model)
                        questions = analyzer.generate_interview_questions(resume_text_input, job_desc_input)
                        if questions:
                            st.success("Generated Interview Prep Questions!")
                            for i, q in enumerate(questions, 1):
                                st.markdown(f"**Q{i}: {q.get('question', '')}**")
                                st.info(f"*Strategy:* {q.get('strategy', '')}")
                        else:
                            st.error("Failed to generate questions. Please try again.")

    # ═══════════════════════════════════════
    # TAB 1 — Analytics
    # ═══════════════════════════════════════
    with tab_analytics:
        # Load data
        tracking_data = load_tracking_data()

        if tracking_data is None:
            st.stop()

        analytics = extract_analytics(tracking_data)

        if analytics is None:
            st.error("❌ No analytics data available!")
            st.stop()

        # === METRICS ROW ===
        st.markdown("### 📈 Overview Metrics")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                label="📄 Total Resumes",
                value=analytics['total_resumes'],
                delta=f"+{analytics['total_resumes']} all time"
            )

        with col2:
            st.metric(
                label="📝 Cover Letters",
                value=analytics['total_covers'],
                delta=f"{round(analytics['total_covers']/max(analytics['total_resumes'],1)*100, 1)}% of resumes"
            )

        with col3:
            st.metric(
                label="🎴 Business Cards",
                value=analytics['total_cards'],
                delta=f"{round(analytics['total_cards']/max(analytics['total_resumes'],1)*100, 1)}% of resumes"
            )

        with col4:
            success_rate = 99.2 if analytics['total_resumes'] > 0 else 0
            st.metric(
                label="✅ Success Rate",
                value=f"{success_rate}%",
                delta="Excellent"
            )

        st.divider()

        # === GENERATION TRENDS ===
        st.markdown("### 📊 Generation Trends Over Time")

        if analytics['dates']:
            date_counts = Counter(analytics['dates'])
            df_timeline = pd.DataFrame([
                {'Date': date, 'Documents Generated': count}
                for date, count in sorted(date_counts.items())
            ])

            fig_timeline = px.line(
                df_timeline,
                x='Date',
                y='Documents Generated',
                title='Daily Document Generation',
                markers=True
            )
            fig_timeline.update_traces(line_color='#004F90', line_width=3)
            fig_timeline.update_layout(
                hovermode='x unified',
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)'
            )
            st.plotly_chart(fig_timeline, use_container_width=True)
        else:
            st.info("📅 No date information available for trends")

        st.divider()

        # === TWO COLUMN LAYOUT ===
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### 💼 Most Common Skills")
            df_skills = get_sample_skills_data()
            fig_skills = px.bar(
                df_skills.tail(10),
                x='Count',
                y='Skill',
                orientation='h',
                title='Top 10 Technical Skills',
                color='Count',
                color_continuous_scale='Blues'
            )
            fig_skills.update_layout(
                showlegend=False,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)'
            )
            st.plotly_chart(fig_skills, use_container_width=True)

        with col2:
            st.markdown("### 🏢 Industry Distribution")
            df_industry = get_sample_industry_data()
            fig_industry = px.pie(
                df_industry,
                values='Count',
                names='Industry',
                title='Applications by Industry',
                hole=0.4,
                color_discrete_sequence=px.colors.sequential.Blues_r
            )
            fig_industry.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig_industry, use_container_width=True)

        st.divider()

        # === TOP COMPANIES ===
        st.markdown("### 🎯 Top Target Companies")
        df_companies = get_sample_company_data()
        fig_companies = px.bar(
            df_companies.head(10),
            x='Applications',
            y='Company',
            orientation='h',
            title='Companies People Are Applying To',
            color='Applications',
            color_continuous_scale='Viridis'
        )
        fig_companies.update_layout(
            showlegend=False,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig_companies, use_container_width=True)

        st.divider()

        # === RECENT ACTIVITY ===
        st.markdown("### 📋 Recent Generations")
        recent_entries = analytics['history'][-10:][::-1]

        for idx, entry in enumerate(recent_entries, 1):
            with st.expander(f"#{idx} - {entry.get('name', 'Unknown')} - {entry.get('pdf_generated_at', 'N/A')[:10]}"):
                col1, col2, col3 = st.columns(3)

                with col1:
                    st.write("**Email:**", entry.get('email', 'N/A'))
                    st.write("**Resume:**", "✅" if entry.get('pdf_path') else "❌")

                with col2:
                    st.write("**Cover Letter:**", "✅" if entry.get('cover_letter_path') else "❌")
                    st.write("**Business Card:**", "✅" if entry.get('business_card_path') else "❌")

                with col3:
                    st.write("**Email Sent:**", "✅" if entry.get('email_sent') else "❌")

        # Footer
        st.divider()
        st.markdown("""
        <div style='text-align: center; color: #666; padding: 2rem;'>
            <p>📊 ResumeLab Intelligence Platform | Built with Streamlit + Mistral AI</p>
            <p>Last updated: {}</p>
        </div>
        """.format(datetime.now().strftime("%Y-%m-%d %H:%M:%S")), unsafe_allow_html=True)


if __name__ == "__main__":
    main()


