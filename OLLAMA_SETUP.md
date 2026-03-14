# Resume Analyzer with Local Ollama (Mistral)

## Overview
The resume analyzer now uses **local Mistral AI through Ollama** instead of cloud APIs. This means:
- ✅ **No API costs** - Completely free to use
- ✅ **Privacy** - Your resume data never leaves your computer
- ✅ **Fast** - No network latency
- ✅ **Offline** - Works without internet connection
- ✅ **No API key needed**

---

## Prerequisites

### 1. Ollama Installed ✅
You already have Ollama installed with Mistral!

### 2. Verify Setup

Check if Ollama is running:
```bash
ollama list
```

You should see `mistral` in the list.

---

## Quick Start

### Step 1: Start Ollama (if not already running)

```bash
ollama serve
```

> **Note**: Ollama usually runs automatically on startup. If you get "address in use", it's already running!

### Step 2: Verify Mistral Model

```bash
ollama pull mistral
```

This ensures you have the latest Mistral model.

### Step 3: Install Python Dependencies

```bash
pip install ollama PyPDF2
```

### Step 4: Test the Analyzer

```bash
python test_analyzer.py
```

---

## Usage

### Basic Usage

```python
from resume_analyzer import ResumeAnalyzer

# Initialize (no API key needed!)
analyzer = ResumeAnalyzer()

# Analyze a resume PDF
result = analyzer.analyze_pdf(
    "resumes/Resume_John_Doe.pdf",
    job_description="Your job description here"
)

# Display results
analyzer.display_analysis(result)
```

### Using Different Mistral Variants

Ollama supports multiple Mistral model sizes:

```python
# Use default mistral
analyzer = ResumeAnalyzer(model="mistral")

# Use specific version
analyzer = ResumeAnalyzer(model="mistral:latest")

# Use smaller/faster variant (if available)
analyzer = ResumeAnalyzer(model="mistral:7b")
```

---

## Available Mistral Models on Ollama

Check available models:
```bash
ollama list
```

Common Mistral variants:
- `mistral` - Latest standard version
- `mistral:7b` - 7 billion parameter model
- `mistral:latest` - Alias for latest version

---

## Performance Comparison

### Local Ollama vs Cloud API

| Feature | Local Ollama | Cloud API |
|---------|-------------|-----------|
| Cost | **Free** | ~$0.02 per analysis |
| Speed | 5-15 sec | 5-10 sec |
| Privacy | **Complete** | Data sent to cloud |
| Internet | Not required | Required |
| Setup | One-time | Need API key |

---

## Troubleshooting

### Error: "Could not connect to Ollama"

**Solution 1**: Check if Ollama is running
```bash
# Windows
ollama serve

# Check status
ollama list
```

**Solution 2**: Restart Ollama
```bash
# Stop and restart Ollama service
# Or restart the Ollama desktop app
```

### Error: "Model not found"

**Solution**: Pull the Mistral model
```bash
ollama pull mistral
```

### Slow Performance

**Tips**:
- Ensure Ollama has sufficient RAM (8GB+ recommended)
- Close other heavy applications
- First run is slower (model loading), subsequent runs are faster
- Consider using a smaller model variant if available

### JSON Parsing Errors

If the model doesn't return valid JSON:
- Update to latest Ollama version: `ollama upgrade`
- Update Mistral model: `ollama pull mistral`
- The prompt specifically requests JSON format

---

## Advanced Configuration

### Custom Ollama Host

If Ollama is running on a different host/port:

```python
import os
os.environ['OLLAMA_HOST'] = 'http://localhost:11434'

analyzer = ResumeAnalyzer()
```

### GPU Acceleration

Ollama automatically uses GPU if available. Check with:
```bash
ollama ps
```

---

## Testing

### Test with Sample Resume

```bash
python test_analyzer.py
```

This will:
1. Find a resume in `resumes/` folder
2. Run general analysis
3. Run targeted analysis with job description
4. Compare results

### Test with Custom Text

```python
from resume_analyzer import ResumeAnalyzer

analyzer = ResumeAnalyzer()

sample_text = """
Your resume content here...
"""

result = analyzer.analyze_resume(sample_text, "")
analyzer.display_analysis(result)
```

---

## What Changed from Cloud API

### Removed
- ❌ Mistral API key requirement
- ❌ `.env` file for API credentials
- ❌ `python-dotenv` dependency
- ❌ `mistralai` package
- ❌ Network dependency
- ❌ Usage costs

### Added
- ✅ Ollama integration
- ✅ Local model support
- ✅ Offline capability
- ✅ Complete privacy

### Same Features
- ✅ 5-factor ATS scoring
- ✅ AI-powered feedback
- ✅ Keyword analysis
- ✅ Actionable recommendations
- ✅ PDF support

---

## Example Output

```
✅ Connected to Ollama. Using model: mistral
📄 Extracting text from PDF: resumes/Resume_John_Doe.pdf
📊 Analyzing resume with Mistral AI (mistral)...

==================================================================================
📊 RESUME ANALYSIS REPORT
==================================================================================

🎯 OVERALL ATS SCORE: 78/100
   Good ATS compatibility. Focus on adding keywords and metrics to reach 85+.

📈 ATS SCORE BREAKDOWN:
----------------------------------------------------------------------------------
  • Keyword Match              82/100 (Weight: 30%) - Strong keyword presence
  • Formatting                 85/100 (Weight: 25%) - Clean, ATS-friendly
  • Completeness               68/100 (Weight: 20%) - Missing metrics
  ...
```

---

## Benefits of Local Mistral

### 1. **Privacy First**
Your resume and job descriptions never leave your machine. Perfect for:
- Confidential job searches
- Sensitive company information
- Personal data protection

### 2. **Cost Effective**
- No per-analysis fees
- No subscription costs
- Unlimited usage

### 3. **Performance**
- Fast local processing
- No network latency
- Works offline

### 4. **Customization**
- Can fine-tune models locally
- Full control over model versions
- Experiment freely without costs

---

## Next Steps

1. ✅ Verify Ollama is running: `ollama list`
2. ✅ Test the analyzer: `python test_analyzer.py`
3. ✅ Analyze your resumes
4. ✅ Compare different job descriptions
5. ✅ Track ATS score improvements

---

## Resources

- **Ollama Documentation**: https://ollama.ai/
- **Mistral AI**: https://mistral.ai/
- **Available Models**: `ollama list`
- **Model Library**: https://ollama.ai/library

---

## Support

If you encounter issues:
1. Check Ollama is running: `ollama serve`
2. Verify model is available: `ollama list`
3. Update Ollama: `ollama upgrade`
4. Check system resources (RAM, disk space)

Enjoy completely free, private, and offline AI-powered resume analysis!
