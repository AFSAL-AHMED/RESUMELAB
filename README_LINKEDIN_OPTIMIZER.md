# LinkedIn Profile Optimizer - Quick Start Guide

## 🎯 What is This?

AI-powered LinkedIn profile analyzer that gives you a **score (0-100)** and **actionable recommendations** to improve your profile and increase recruiter visibility.

---

## ✨ Features

- **Profile Scoring**: Get a 0-100 score with detailed breakdown
- **Section Analysis**: Headline, About, Experience, Skills, Education
- **Keyword Optimization**: Find missing industry keywords
- **AI Recommendations**: Get 3-5 specific improvements
- **10 Industries Supported**: Software, Data Science, Product, Marketing, Sales, Finance, Design, HR, Operations, Customer Success

---

## 🚀 Quick Start

### 1. **Prerequisites**

Make sure you have:
- Ollama running: `ollama serve`
- Phi3 model installed: `ollama pull phi3`

### 2. **Run the Dashboard**

```bash
streamlit run linkedin_dashboard.py
```

### 3. **Analyze Your Profile**

1. Copy your LinkedIn profile (all sections)
2. Paste into the text area
3. Select your industry
4. Click "Analyze Profile"
5. Get instant score + recommendations!

---

## 🧪 Run Tests

To verify everything works:

```bash
python test_linkedin_optimizer.py
```

This will test with sample profiles and show you how the scoring works.

---

## 📊 How Scoring Works

| Section | Weight | What We Check |
|---------|--------|---------------|
| **Headline** | 25% | Length, keywords, value proposition |
| **About** | 20% | Length, first-person, metrics, keywords |
| **Experience** | 20% | Action verbs, quantifiable achievements |
| **Skills** | 15% | Count (aim for 20+), relevance |
| **Education** | 10% | Degree, institution, year |
| **Completeness** | 10% | All sections filled |

---

## 💡 Example Results

### Weak Profile (Score: 45/100)
```
❌ ISSUES:
• Headline too generic - just "Software Developer at XYZ"
• About section too short (< 100 chars)
• Missing quantifiable achievements
• Only 5 skills listed (need 20+)

💡 RECOMMENDATIONS:
1. Add top 3 skills and value prop to headline
2. Expand About to 300+ words with metrics
3. Add "improved by X%" achievements
```

### Strong Profile (Score: 88/100)
```
✅ STRENGTHS:
• Clear, keyword-rich headline
• Detailed About with achievements
• Experience shows metrics (%, $, growth)
• 30+ relevant skills listed

💡 RECOMMENDATIONS:
1. Add 3 trending keywords: Kubernetes, GenAI, MLOps
2. Request 2 recommendations from colleagues
```

---

## 📁 Files Created

```
resume automation/
├── linkedin_optimizer.py          # Core analysis engine
├── linkedin_keywords.json         # Keyword database (10 industries)
├── linkedin_dashboard.py          # Streamlit UI
└── test_linkedin_optimizer.py     # Test suite
```

---

## 🎓 Supported Industries

1. **Software Engineering** - Python, AWS, Docker, Kubernetes, etc.
2. **Data Science** - ML, TensorFlow, PyTorch, NLP, etc.
3. **Product Management** - Roadmap, Agile, User Stories, etc.
4. **Marketing** - SEO, SEM, Google Ads, Growth, etc.
5. **Sales** - B2B, Enterprise, SaaS, CRM, etc.
6. **Finance** - FP&A, Valuation, Financial Modeling, etc.
7. **Design** - UI/UX, Figma, Prototyping, etc.
8. **Human Resources** - Recruiting, HRIS, Talent Acquisition, etc.
9. **Operations** - Supply Chain, Process Improvement, etc.
10. **Customer Success** - Account Management, SaaS, Retention, etc.

---

## 🔧 Troubleshooting

### Error: "Ollama connection failed"
```bash
# Start Ollama
ollama serve

# In new terminal, pull model
ollama pull phi3
```

### Error: "linkedin_keywords.json not found"
- Make sure you're running from the project directory
- File should be in the same folder as `linkedin_optimizer.py`

### Dashboard won't start
```bash
# Install Streamlit if missing
pip install streamlit

# Run dashboard
streamlit run linkedin_dashboard.py
```

---

## 📈 Next Steps (Phase 2)

Coming soon:
- ✨ Headline Generator (5-10 AI-generated options)
- 🔗 Resume-to-LinkedIn Sync
- 📊 Before/After Comparison
- 💳 Payment Integration

---

## 💰 Monetization Plan (Future)

| Tier | Price | Features |
|------|-------|----------|
| Free | ₹0 | Score + 3 tips (1/day) |
| Basic | ₹299 | Full analysis + Headlines |
| Pro | ₹699 | + Resume sync + Unlimited |

---

## 🤝 Support

Found a bug? Have suggestions?
- Check the test file for examples
- Try different industries
- Review the keyword database for your field

---

**Built with ❤️ for job seekers**
