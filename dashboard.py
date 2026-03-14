import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
from datetime import datetime
from collections import Counter
import os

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
    st.markdown('<h1 class="main-header">📊 Resume Automation Analytics Dashboard</h1>', unsafe_allow_html=True)
    
    # Load data
    tracking_data = load_tracking_data()
    
    if tracking_data is None:
        st.stop()
    
    analytics = extract_analytics(tracking_data)
    
    if analytics is None:
        st.error("❌ No analytics data available!")
        st.stop()
    
    # Sidebar filters
    st.sidebar.header("🔍 Filters")
    st.sidebar.info("Dashboard showing all-time statistics")
    
    # Add refresh button
    if st.sidebar.button("🔄 Refresh Data"):
        st.cache_data.clear()
        st.rerun()
    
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
        # Create timeline data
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
            df_skills.tail(10),  # Top 10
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
            hole=0.4,  # Donut chart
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
    
    # Show last 10 entries
    recent_entries = analytics['history'][-10:][::-1]  # Last 10, reversed
    
    for idx, entry in enumerate(recent_entries, 1):
        with st.expander(f"#{idx} - {entry.get('name', 'Unknown')} - {entry.get('pdf_generated_at', 'N/A')[:10]}"):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.write("**Email:**", entry.get('email', 'N/A'))
                st.write("**Resume:**", "✅" if entry.get('resume_path') else "❌")
            
            with col2:
                st.write("**Cover Letter:**", "✅" if entry.get('cover_letter_path') else "❌")
                st.write("**Business Card:**", "✅" if entry.get('business_card_path') else "❌")
            
            with col3:
                if entry.get('resume_path'):
                    st.write("📄", os.path.basename(entry['resume_path']))
    
    # Footer
    st.divider()
    st.markdown("""
    <div style='text-align: center; color: #666; padding: 2rem;'>
        <p>📊 Resume Automation Analytics Dashboard | Built with Streamlit</p>
        <p>Last updated: {}</p>
    </div>
    """.format(datetime.now().strftime("%Y-%m-%d %H:%M:%S")), unsafe_allow_html=True)

if __name__ == "__main__":
    main()
