# Resume Automation System

A powerful, AI-driven suite that automatically generates professional Resumes, Cover Letters, and Business Cards in beautiful LaTeX formats directly from Google Sheets data. It also features a fully comprehensive LinkedIn Profile Optimizer.

![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)
![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)

## 🌟 Features

- **Automated Resume Builder (`main.py`)**: Fetches data from a Google Forms/Sheets integration, parses the data, and renders a perfectly formatted ATS-friendly PDF using LaTeX templates.
- **AI Cover Letter Generator**: Customizes cover letters specifically targeted to the role, industry, and company.
- **Business Card Generator**: Automatically designs clean LaTeX business cards.
- **LinkedIn Profile Optimizer (`linkedin_dashboard.py`)**: A Streamlit dashboard that analyzes your resume and suggests LinkedIn headline variants and About sections. Powers Phase 2 features including AI generating text that fits LinkedIn perfectly.

## 🚀 Quick Start

### 1. Requirements

Ensure you have Python 3.9+ and LaTeX installed on your system (e.g., MiKTeX or TeX Live).

Install Python dependencies:
```bash
pip install -r requirements.txt
```

### 2. Setup Google Credentials (For Google Sheets Sync)

Place your `credentials.json` (Google Service Account key) in the root directory. 
Make sure you update the `SHEET_NAME` variable in `main.py` and share the specified Google Sheet with your Google Service Account email.

### 3. Usage

**Generate Resumes from Google Sheets**
```bash
python main.py
```

**Run the LinkedIn Optimizer Dashboard**
```bash
streamlit run linkedin_dashboard.py
```

**Test AI Resume Analysis (Uses Ollama with Phi3 or Mistral)**
```bash
python test_analyzer.py
```

## 🛠️ Tech Stack
- **Backend:** Python
- **AI/LLM:** Local LLMs powered by [Ollama](https://ollama.ai/) (Mistral, Phi3) + Mistral API
- **Display/UI:** Streamlit
- **PDF Generation:** pdflatex (MiKTeX/TeX Live)
- **Data Source:** Google Sheets API

## ⚖️ License
This project is licensed under the [GNU Affero General Public License v3.0 (AGPL-3.0)](LICENSE). Open-sourcing this tool to help others create beautiful resumes automatically!
