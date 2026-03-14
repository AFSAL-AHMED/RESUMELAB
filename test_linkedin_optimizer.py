"""
Test LinkedIn Profile Optimizer
================================
Quick test script to verify the LinkedIn optimizer is working correctly
"""

from linkedin_optimizer import LinkedInOptimizer

# Sample profile for testing
SAMPLE_PROFILE = """
John Doe - Software Developer at XYZ Company

About
I am a software developer with 3 years of experience working on web applications. 
I enjoy coding and solving problems.

Experience
Software Developer at XYZ Company (2021 - Present)
- Worked on various web applications
- Fixed bugs and added new features
- Collaborated with team members

Junior Developer at ABC Startup (2019 - 2021)
- Built REST APIs
- Worked with databases

Skills
Python, JavaScript, HTML, CSS, Git, SQL

Education
Bachelor of Technology in Computer Science
ABC University
Graduated: 2019
"""

BETTER_PROFILE = """
John Doe - Senior Software Engineer | Python & AWS | Building Scalable Cloud Systems

About
I'm a passionate software engineer with 5+ years of experience architecting and building 
cloud-native applications that serve millions of users. I specialize in Python, AWS, and 
microservices architecture. At my current role, I led the migration to Kubernetes which 
improved our deployment efficiency by 60% and reduced infrastructure costs by $200K annually.

I'm particularly interested in DevOps, AI/ML integration, and building developer tools that 
improve team productivity. When I'm not coding, I mentor junior developers and contribute 
to open-source projects.

Experience
Senior Software Engineer at Tech Corp (2022 - Present)
- Led development of microservices architecture serving 2M+ daily active users
- Architected CI/CD pipeline reducing deployment time from 2 hours to 15 minutes
- Mentored team of 4 junior developers, improving code quality by 40%
- Implemented monitoring with Prometheus and Grafana, reducing downtime by 80%

Software Engineer at Startup Inc (2019 - 2022)
- Built RESTful APIs handling 100K+ requests per day
- Optimized database queries reducing response time by 50%
- Developed automated testing framework increasing code coverage to 85%

Skills
Python, AWS, Docker, Kubernetes, React, Node.js, PostgreSQL, MongoDB, Redis, 
GraphQL, REST API, CI/CD, Jenkins, Git, Linux, Agile, Microservices, 
TensorFlow, Machine Learning, FastAPI, Django

Education
Master of Computer Science
Stanford University
Graduated: 2019

Bachelor of Technology in Computer Science
MIT
Graduated: 2017
"""


def test_basic_analysis():
    """Test basic profile analysis"""
    print("\n" + "=" * 80)
    print("TEST 1: Basic Profile Analysis (Weak Profile)")
    print("=" * 80)
    
    optimizer = LinkedInOptimizer(model="phi3:latest")
    result = optimizer.analyze_profile(SAMPLE_PROFILE, industry="software_engineering")
    optimizer.display_analysis(result)
    
    assert result['overall_score'] < 70, "Weak profile should score below 70"
    print("\n✅ Test 1 Passed: Weak profile correctly identified")


def test_better_profile():
    """Test with a better optimized profile"""
    print("\n" + "=" * 80)
    print("TEST 2: Optimized Profile Analysis (Strong Profile)")
    print("=" * 80)
    
    optimizer = LinkedInOptimizer(model="phi3:latest")
    result = optimizer.analyze_profile(BETTER_PROFILE, industry="software_engineering")
    optimizer.display_analysis(result)
    
    assert result['overall_score'] > 70, "Strong profile should score above 70"
    print("\n✅ Test 2 Passed: Strong profile correctly scored high")


def test_keyword_matching():
    """Test keyword matching functionality"""
    print("\n" + "=" * 80)
    print("TEST 3: Keyword Matching")
    print("=" * 80)
    
    optimizer = LinkedInOptimizer()
    result = optimizer.analyze_profile(BETTER_PROFILE, industry="software_engineering")
    
    kw = result['keyword_analysis']
    print(f"\n✅ Matched: {len(kw['matched'])} keywords")
    print(f"❌ Missing: {len(kw['missing'])} keywords")
    print(f"🔥 Trending (Missing): {len(kw.get('trending_missing', []))} keywords")
    
    assert len(kw['matched']) > 5, "Should match at least 5 keywords"
    print("\n✅ Test 3 Passed: Keyword matching works")


def test_all_industries():
    """Test that all industries are loaded correctly"""
    print("\n" + "=" * 80)
    print("TEST 4: Industry Database")
    print("=" * 80)
    
    optimizer = LinkedInOptimizer()
    industries = optimizer.keywords_db.get('industries', {})
    
    print(f"\n📊 Loaded {len(industries)} industries:")
    for industry in industries.keys():
        core_kw_count = len(industries[industry]['core_keywords'])
        print(f"  • {industry.replace('_', ' ').title()}: {core_kw_count} core keywords")
    
    assert len(industries) >= 5, "Should have at least 5 industries"
    print("\n✅ Test 4 Passed: Industry database loaded")


if __name__ == "__main__":
    print("\n🧪 LinkedIn Optimizer Test Suite")
    print("=" * 80)
    print("\n⚠️  Make sure Ollama is running: ollama serve")
    print("⚠️  Make sure phi3 model is available: ollama pull phi3")
    
    input("\nPress Enter to start tests...")
    
    try:
        # Run tests
        test_all_industries()
        test_keyword_matching()
        test_basic_analysis()
        test_better_profile()
        
        print("\n" + "=" * 80)
        print("✅ ALL TESTS PASSED!")
        print("=" * 80)
        print("\n💡 Next steps:")
        print("  1. Run the dashboard: streamlit run linkedin_dashboard.py")
        print("  2. Test with your own LinkedIn profile")
        print("  3. Compare scores before and after optimization")
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        print("\nTroubleshooting:")
        print("  • Make sure Ollama is running")
        print("  • Make sure phi3 model is available")
        print("  • Check that linkedin_keywords.json exists")
