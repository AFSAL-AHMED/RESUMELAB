"""
Test LinkedIn Content Generator - Phase 2
==========================================
Test script for headline generation, About section, and content tools
"""

from linkedin_content_generator import LinkedInContentGenerator

# Sample data
SAMPLE_PROFILE = {
    'headline': 'Software Developer at XYZ Company',
    'skills': 'Python, JavaScript, AWS, Docker, React, Node.js, PostgreSQL',
    'experience': """Senior Software Engineer at Tech Corp (2022-Present)
- Led development of microservices architecture serving 2M+ daily users
- Improved deployment efficiency by 60%
- Mentored team of 4 junior developers

Software Engineer at Startup Inc (2019-2022)
- Built RESTful APIs handling 100K+ requests per day
- Reduced database query time by 50%""",
    'about': 'Passionate software engineer with 5 years of experience.',
    'education': 'Master of Computer Science, Stanford University, 2019'
}


def test_headline_generation():
    """Test AI headline generation"""
    print("\n" + "=" * 80)
    print("TEST 1: Headline Generation")
    print("=" * 80)
    
    generator = LinkedInContentGenerator(model="phi3:latest")
    
    print(f"\nCurrent Headline: {SAMPLE_PROFILE['headline']}")
    print(f"Skills: {SAMPLE_PROFILE['skills']}")
    print("\nGenerating 5 headline variants...")
    
    headlines = generator.generate_headlines(
        SAMPLE_PROFILE['headline'],
        SAMPLE_PROFILE,
        industry='software_engineering',
        count=5
    )
    
    print(f"\n✅ Generated {len(headlines)} headlines:\n")
    
    for i, h in enumerate(headlines, 1):
        print(f"Option {i}: {h['style']}")
        print(f"  Headline: {h['headline']}")
        print(f"  Length: {h['length']}/220 chars")
        print(f"  Why: {h['explanation']}")
        print()
    
    assert len(headlines) > 0, "Should generate at least 1 headline"
    assert all(h['length'] <= 220 for h in headlines), "All headlines must be under 220 chars"
    
    print("✅ Test 1 Passed: Headlines generated successfully\n")


def test_about_section_generation():
    """Test About section generation"""
    print("\n" + "=" * 80)
    print("TEST 2: About Section Generation")
    print("=" * 80)
    
    generator = LinkedInContentGenerator(model="phi3:latest")
    
    print(f"\nSkills: {SAMPLE_PROFILE['skills']}")
    print(f"Experience Summary: {SAMPLE_PROFILE['experience'][:150]}...")
    print("\nGenerating About section...")
    
    about_text = generator.generate_about_section(
        SAMPLE_PROFILE,
        target_length=500
    )
    
    print(f"\n✅ Generated About section ({len(about_text)} characters):\n")
    print("-" * 80)
    print(about_text)
    print("-" * 80)
    
    assert len(about_text) > 100, "About section should be substantial"
    assert len(about_text) <= 1000, "About section shouldn't be too long"
    assert 'i' in about_text.lower() or 'my' in about_text.lower(), "Should use first person"
    
    print("\n✅ Test 2 Passed: About section generated successfully\n")


def test_headline_length_optimization():
    """Test headline length optimization"""
    print("\n" + "=" * 80)
    print("TEST 3: Headline Length Optimization")
    print("=" * 80)
    
    generator = LinkedInContentGenerator()
    
    # Test with too-long headline
    long_headline = "Senior Software Engineer | Python | AWS | Docker | Kubernetes | React | Node.js | PostgreSQL | MongoDB | Redis | GraphQL | CI/CD | Jenkins | Terraform | Building Scalable Cloud-Native Applications for Global Enterprises"
    
    print(f"\nOriginal headline: {long_headline}")
    print(f"Length: {len(long_headline)} chars")
    
    optimized, length, status = generator.optimize_headline_length(long_headline)
    
    print(f"\nOptimized headline: {optimized}")
    print(f"New length: {length} chars")
    print(f"Status: {status}")
    
    assert length <= 220, "Optimized headline must fit LinkedIn limit"
    
    print("\n✅ Test 3 Passed: Headline optimization works\n")


def test_resume_to_linkedin():
    """Test resume-to-LinkedIn conversion"""
    print("\n" + "=" * 80)
    print("TEST 4: Resume-to-LinkedIn Conversion")
    print("=" * 80)
    
    generator = LinkedInContentGenerator()
    
    resume_data = {
        'name': 'John Doe',
        'title': 'Senior Software Engineer',
        'skills': 'Python, AWS, Docker, Kubernetes',
        'summary': 'Experienced software engineer specializing in cloud architecture.',
        'experience': """• Led team of 4 developers
• Built microservices handling 1M+ requests/day
• Improved system performance by 40%""",
        'education': 'M.S. Computer Science, Stanford University, 2019'
    }
    
    print("\nConverting resume to LinkedIn format...")
    
    linkedin_data = generator.convert_resume_to_linkedin(resume_data)
    
    print("\n✅ Converted data:\n")
    for section, content in linkedin_data.items():
        print(f"{section.upper()}:")
        print(f"  {content[:200]}{'...' if len(content) > 200 else ''}")
        print()
    
    assert 'headline' in linkedin_data, "Should generate headline"
    assert 'about' in linkedin_data or 'experience' in linkedin_data, "Should have content"
    
    print("✅ Test 4 Passed: Resume conversion successful\n")


def test_connection_message():
    """Test connection request message generation"""
    print("\n" + "=" * 80)
    print("TEST 5: Connection Request Message")
    print("=" * 80)
    
    generator = LinkedInContentGenerator(model="phi3:latest")
    
    message = generator.generate_connection_message(
        target_name="Sarah Johnson",
        target_company="Google",
        target_role="Technical Recruiter",
        your_background="Software Engineer with 5 years Python/AWS experience"
    )
    
    print(f"\nGenerated connection message ({len(message)} chars):\n")
    print("-" * 80)
    print(message)
    print("-" * 80)
    
    assert len(message) <= 300, "Message must fit LinkedIn's 300 char limit"
    assert "Sarah" in message or "sarah" in message, "Should personalize with name"
    
    print("\n✅ Test 5 Passed: Connection message generated\n")


def run_all_tests():
    """Run all Phase 2 tests"""
    print("\n" + "=" * 80)
    print("🧪 LINKEDIN CONTENT GENERATOR - PHASE 2 TEST SUITE")
    print("=" * 80)
    print("\n⚠️  Make sure Ollama is running: ollama serve")
    print("⚠️  Make sure phi3 model is available: ollama pull phi3")
    
    input("\nPress Enter to start tests...")
    
    try:
        test_headline_generation()
        test_about_section_generation()
        test_headline_length_optimization()
        test_resume_to_linkedin()
        test_connection_message()
        
        print("\n" + "=" * 80)
        print("✅ ALL PHASE 2 TESTS PASSED!")
        print("=" * 80)
        print("\n💡 Next steps:")
        print("  1. Run the enhanced dashboard: streamlit run linkedin_dashboard.py")
        print("  2. Try the 'Generate Headlines' tool")
        print("  3. Test the 'Generate About Section' tool")
        print("  4. Compare multiple headline styles")
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        print("\nTroubleshooting:")
        print("  • Make sure Ollama is running")
        print("  • Make sure phi3 model is available")
        print("  • Check error details above")


if __name__ == "__main__":
    run_all_tests()
