# Quick Start - Choose Your Model

You have **phi3** installed. You can use either:

## Option 1: Use phi3 (Already Installed) ✅
```python
from resume_analyzer import ResumeAnalyzer
analyzer = ResumeAnalyzer(model="phi3:latest")
```

## Option 2: Install Mistral
```bash
ollama pull mistral
```

Then use:
```python
from resume_analyzer import ResumeAnalyzer
analyzer = ResumeAnalyzer(model="mistral")
```

## Test It Now

```bash
python test_analyzer.py
```

**Note**: The test script uses "mistral" by default. If you want to use phi3 without installing mistral, edit line 18 in `test_analyzer.py`:
```python
analyzer = ResumeAnalyzer(model="phi3:latest")
```

Both models work great for resume analysis!
