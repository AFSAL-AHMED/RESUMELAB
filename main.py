"""
AI Resume Builder - Automated Resume Generation Pipeline
========================================================
This script:
1. Fetches user data from Google Sheets
2. Checks which entries are already processed (using tracking log)
3. Fills a LaTeX resume template with NEW data only
4. Compiles the LaTeX file to PDF using MiKTeX (pdflatex)
5. Logs all generated resumes for tracking
"""

import os
import sys
import subprocess
import json
import hashlib
from datetime import datetime
import gspread
from google.oauth2.service_account import Credentials
from email_sender import EmailSender
from resume_analyzer import ResumeAnalyzer  # New AI integration

# Fix Unicode encoding for Windows console
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

# ============ CONFIGURATION ============
TEMPLATE_PATH = "templates/resume_template.tex"  # Original Professional template as requested
OUTPUT_DIR = "resumes"
COVER_LETTER_DIR = "resumes"  # Save cover letters in same directory
BUSINESS_CARD_DIR = "resumes"  # Save business cards in same directory
BUSINESS_CARD_TEMPLATE = "templates/business_card_professional.tex"

# Resume Template Selection
RESUME_TEMPLATES = {
    "modern": "templates/modern_template.tex",
    "classic": "templates/classic_template.tex",
    "ats": "templates/ats_template.tex",
    "ats-friendly": "templates/ats_template.tex",  # Alias
    "professional": "templates/resume_template.tex", # Original Professional
    "p1": "templates/p1_template.tex"  # High-end serif/Times design
}
DEFAULT_TEMPLATE = "professional"  # Set to Professional (Latin Modern font)
CREDENTIALS_FILE = "credentials.json"
SHEET_NAME = "AI Resume Builder Intake (Responses)"
TRACKING_LOG = "resume_tracking.json"  # Tracks all processed entries

# Cover Letter Template Mapping
COVER_LETTER_TEMPLATES = {
    "Technology/IT": "templates/cover_letter_technology.tex",
    "Business/Finance": "templates/cover_letter_business.tex",
    "Healthcare/Medical": "templates/cover_letter_generic.tex",
    "Education/Academic": "templates/cover_letter_generic.tex",
    "Engineering (Non-IT)": "templates/cover_letter_generic.tex",
    "Creative/Design": "templates/cover_letter_generic.tex",
    "Marketing/Sales": "templates/cover_letter_business.tex",
    "General/Other": "templates/cover_letter_generic.tex",
}

# Define the scope for Google Sheets API
SCOPE = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

# ============ PLACEHOLDER MAPPING ============
# Maps Google Sheet column headers (exact names) to LaTeX placeholders
PLACEHOLDER_MAP = {
    "Full Name *": "<<FULL_NAME>>",
    "Email *": "<<EMAIL>>",
    "Phone Number": "<<PHONE>>",
    "LinkedIn Profile URL": "<<LINKEDIN>>",
    "GitHub Profile URL": "<<GITHUB>>",
    "Professional Summary / Career Objective": "<<PROFESSIONAL_SUMMARY>>",
    "Degree *": "<<DEGREE>>",
    "College Name *": "<<COLLEGE_NAME>>",
    "Year of Passing": "<<YEAR_OF_PASSING>>",
    "CGPA/Percentage": "<<CGPA>>",
    "Technical Skills * (List key programming languages, software, frameworks, etc.)": "<<TECHNICAL_SKILLS>>",
    "Soft Skills (e.g., Communication, Teamwork, Leadership)": "<<SOFT_SKILLS>>",
    "Languages Known (e.g., English, Spanish, Hindi)": "<<LANGUAGES>>",
    "Project 1 Name *": "<<PROJECT1_NAME>>",
    "Tech Stack Used * (for Project 1)": "<<PROJECT1_TECH>>",
    "Project 1 Description *": "<<PROJECT1_DESCRIPTION>>",
    "Project Links * (Live URL or GitHub Repository for Project 1)": "<<PROJECT1_LINK>>",
    "Project 2 Name (Optional)": "<<PROJECT2_NAME>>",
    "Tech Stack used (for project 2)": "<<PROJECT2_TECH>>",
    "project 2 Description": "<<PROJECT2_DESCRIPTION>>",
    "Project Links (Live URL or GitHub Repository for Project 2)": "<<PROJECT2_LINK>>",
    "Project 3 Name (Optional)": "<<PROJECT3_NAME>>",
    "Tech Stack used (for project 3)": "<<PROJECT3_TECH>>",
    "project 3 Description": "<<PROJECT3_DESCRIPTION>>",
    "Project Links (Live URL or GitHub Repository for Project 3)": "<<PROJECT3_LINK>>",
    "Role": "<<ROLE>>",
    "Company Name": "<<COMPANY_NAME>>",
    "Work Description (Key responsibilities and achievements)": "<<WORK_DESCRIPTION>>",
    "Achievements/Certifications": "<<ACHIEVEMENTS>>",
    "Interests/Hobbies": "<<INTERESTS>>",
    # Cover Letter specific fields (using exact column names from form)
    "Enable Cover Letter?": "<<WANT_COVER_LETTER>>",
    "Target Company Name": "<<TARGET_COMPANY>>",  # This will be read from column 26 if named correctly
    "Target Position/Job Title": "<<TARGET_POSITION>>",
    "Industry Type": "<<INDUSTRY>>",
    "Company Interest( Why are you interested in this company?)": "<<COMPANY_INTEREST>>",
    "Key Achievements(List 2-3 specific achievements or experiences most relevant to this position)": "<<KEY_ACHIEVEMENTS>>",
    "Additional Notes": "<<ADDITIONAL_NOTES>>",
    # Business Card specific field
    "Enable Business Card?": "<<WANT_BUSINESS_CARD>>",
    # Resume Template Selection
    "Choose Your Resume Template": "Template Preference",
}


# ============ TRACKING SYSTEM ============

def load_tracking_log():
    """Load the tracking log from JSON file."""
    if os.path.exists(TRACKING_LOG):
        with open(TRACKING_LOG, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"processed_entries": [], "resume_history": []}


def save_tracking_log(log_data):
    """Save the tracking log to JSON file."""
    with open(TRACKING_LOG, 'w', encoding='utf-8') as f:
        json.dump(log_data, f, indent=2, ensure_ascii=False)


def generate_entry_id(user_data):
    """Generate a unique ID for an entry based on timestamp and email."""
    # Use timestamp + email as unique identifier
    timestamp = user_data.get("Timestamp", "")
    email = user_data.get("Email *", "")
    unique_string = f"{timestamp}_{email}"
    return hashlib.md5(unique_string.encode()).hexdigest()


def is_already_processed(entry_id, tracking_log):
    """Check if an entry has already been processed."""
    return entry_id in tracking_log["processed_entries"]


def add_to_tracking_log(tracking_log, entry_id, user_data, pdf_path, cover_letter_path=None, business_card_path=None):
    """Add a processed entry to the tracking log."""
    # Mark as processed
    tracking_log["processed_entries"].append(entry_id)
    
    # Add to resume history with full details
    history_entry = {
        "id": entry_id,
        "name": user_data.get("Full Name *", "Unknown"),
        "email": user_data.get("Email *", ""),
        "phone": user_data.get("Phone Number", ""),
        "form_timestamp": user_data.get("Timestamp", ""),
        "pdf_generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "pdf_path": pdf_path,
        "cover_letter_path": cover_letter_path if cover_letter_path else None,
        "business_card_path": business_card_path if business_card_path else None,
        "email_sent": False,
        "status": "success"
    }
    tracking_log["resume_history"].append(history_entry)
    
    return tracking_log



def show_tracking_summary(tracking_log):
    """Display a summary of all generated resumes."""
    print("\n" + "="*90)
    print("📊 RESUME, COVER LETTER & BUSINESS CARD TRACKING DASHBOARD")
    print("="*90)
    
    history = tracking_log.get("resume_history", [])
    
    if not history:
        print("📭 No resumes generated yet.")
        return
    
    # Count cover letters and business cards
    cover_letters_count = sum(1 for entry in history if entry.get("cover_letter_path"))
    business_cards_count = sum(1 for entry in history if entry.get("business_card_path"))
    
    print(f"\n📁 Total Resumes Generated: {len(history)}")
    print(f"📝 Cover Letters Generated: {cover_letters_count}")
    print(f"🎴 Business Cards Generated: {business_cards_count}\n")
    print("-"*120)
    print(f"{'#':<4} {'Name':<25} {'Email':<30} {'Cover Letter':<15} {'Business Card':<15} {'Email Sent':<10}")
    print("-"*120)
    
    for i, entry in enumerate(history, 1):
        name = entry.get("name", "Unknown")[:24]
        email = entry.get("email", "")[:29]
        has_cover = "✅ Yes" if entry.get("cover_letter_path") else "❌ No"
        has_card = "✅ Yes" if entry.get("business_card_path") else "❌ No"
        email_status = "✅ Sent" if entry.get("email_sent") else "❌ No"
        print(f"{i:<4} {name:<25} {email:<30} {has_cover:<15} {has_card:<15} {email_status:<10}")
    
    print("-"*90)
    print(f"\n📂 All PDFs saved in: {os.path.abspath(OUTPUT_DIR)}")
    print("="*90)


# ============ GOOGLE SHEETS ============

def fetch_google_sheets_data():
    """Fetch all responses from Google Sheets."""
    print("📊 Connecting to Google Sheets...")
    
    try:
        creds = Credentials.from_service_account_file(CREDENTIALS_FILE, scopes=SCOPE)
        client = gspread.authorize(creds)
        
        sheet = client.open(SHEET_NAME).sheet1
        
        # Try to get all records
        try:
            rows = sheet.get_all_records()
        except Exception as e:
            error_msg = str(e)
            if "duplicate" in error_msg.lower():
                print(f"\n⚠️  Duplicate column headers detected!")
                print("   Using workaround to handle duplicate headers...")
                
                # Manually construct records with modified headers to avoid duplicates
                all_values = sheet.get_all_values()
                if len(all_values) < 2:
                    print("✅ Found 0 responses in the sheet.\n")
                    return []
                
                headers = all_values[0]
                # Make headers unique by appending suffix for duplicates
                seen = {}
                unique_headers = []
                for header in headers:
                    if header in seen:
                        seen[header] += 1
                        unique_headers.append(f"{header}_{seen[header]}")
                    else:
                        seen[header] = 1
                        unique_headers.append(header)
                
                # Map the second "Company Name" to "Target Company Name" for clarity
                for i, header in enumerate(unique_headers):
                    if header == "Company Name_2":
                        unique_headers[i] = "Target Company Name"
                
                # Construct records
                rows = []
                for row_values in all_values[1:]:  # Skip header row
                    record = {}
                    for i, value in enumerate(row_values):
                        if i < len(unique_headers):
                            record[unique_headers[i]] = value
                    rows.append(record)
                
                print(f"✅ Found {len(rows)} total response(s) in the sheet.\n")
                return rows
            else:
                print(f"\n⚠️  Error fetching records: {e}")
                print("\n💡 This often happens when:")
                print("   1. There are duplicate column headers in your Google Sheet")
                print("   2. There are empty column headers")
                print("   3. The first row doesn't contain unique header names")
                print("\nPlease check your Google Sheet and ensure:")
                print("   ✓ All column headers are unique")
                print("   ✓ No empty column headers")
                print("   ✓ First row contains all field names")
                raise e
        
        print(f"✅ Found {len(rows)} total response(s) in the sheet.\n")
        return rows
    except FileNotFoundError:
        print(f"❌ Credentials file not found: {CREDENTIALS_FILE}")
        print("   Make sure the credentials.json file exists in the project directory.")
        raise
    except gspread.exceptions.SpreadsheetNotFound:
        print(f"❌ Google Sheet not found: {SHEET_NAME}")
        print("   Make sure:")
        print("   1. The sheet name is exactly correct (case-sensitive)")
        print("   2. You've shared the sheet with your service account email")
        raise


# ============ LATEX PROCESSING ============

def escape_latex(text):
    """Escape special LaTeX characters in text."""
    if not isinstance(text, str):
        text = str(text)
    
    # Characters that need escaping in LaTeX
    latex_special_chars = {
        '&': r'\&',
        '%': r'\%',
        '$': r'\$',
        '#': r'\#',
        '_': r'\_',
        '{': r'\{',
        '}': r'\}',
        '~': r'\textasciitilde{}',
        '^': r'\textasciicircum{}',
    }
    
    for char, replacement in latex_special_chars.items():
        text = text.replace(char, replacement)
    
    return text


def fill_template(user_data, template_path=None):
    """Fill the LaTeX template with user data."""
    # Use provided template or default
    if template_path is None:
        template_path = TEMPLATE_PATH
    
    print(f"📝 Reading LaTeX template: {template_path}...")
    
    with open(template_path, 'r', encoding='utf-8') as f:
        template_content = f.read()
    
    filled_content = template_content
    
    # DYNAMIC SECTION REMOVAL
    # Define which markers correspond to which user data keys
    import re
    SECTION_MAPPING = {
        "PROJECTS": "Project 1 Name *",
        "PROJECT2": "project 2 Description",
        "PROJECT3": "project 3 Description",
        "EXPERIENCE": "Company Name",
        "ACHIEVEMENTS": "Achievements/Certifications",
        "INTERESTS": "Interests/Hobbies",
        "LINKEDIN": "LinkedIn Profile URL",
        "GITHUB": "GitHub Profile URL"
    }
    
    for section_key, user_key in SECTION_MAPPING.items():
        value = user_data.get(user_key, "")
        
        # Robust type handling: convert lists/non-strings to string
        if isinstance(value, list):
            value = "\n".join(str(item) for item in value)
        else:
            value = str(value)
            
        value = value.strip()
        # If value is missing, empty, or 'N/A', remove the entire section block
        if not value or value.lower() == 'n/a':
            # Updated pattern to be more flexible with spaces and handle the LaTeX markers exactly
            pattern = rf"%\s*%\s*SECTION_START:{section_key}%.*?%\s*%\s*SECTION_END:{section_key}%"
            filled_content = re.sub(pattern, "", filled_content, flags=re.DOTALL)
            print(f"🧹 Removed empty section: {section_key}")

    # Replace each placeholder with corresponding data
    for sheet_column, placeholder in PLACEHOLDER_MAP.items():
        value = user_data.get(sheet_column, "")
        
        # Handle empty values with a placeholder text
        if not value or str(value).strip() == "":
            value = "N/A"
            
        # Clean URLs to prevent layout breaking
        if placeholder in ["<<LINKEDIN>>", "<<GITHUB>>"]:
            value = str(value).split('?')[0]  # Remove tracking params
            if value.endswith('/'): value = value[:-1]  # Remove trailing slash
        
        # Escape special LaTeX characters
        escaped_value = escape_latex(value)
        
        # Final safety check: if value is still N/A for a placeholder, make it empty
        if escaped_value == "N/A":
            escaped_value = ""
            
        filled_content = filled_content.replace(placeholder, escaped_value)
        
    return filled_content


def compile_to_pdf(tex_content, output_name, output_dir=None):
    """Compile LaTeX content to PDF using pdflatex (MiKTeX)."""
    
    # Use provided output_dir or default to OUTPUT_DIR
    if output_dir is None:
        output_dir = OUTPUT_DIR
    
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Clean filename (remove special characters)
    safe_name = "".join(c for c in output_name if c.isalnum() or c in (' ', '-', '_')).strip()
    safe_name = safe_name.replace(' ', '_')
    
    tex_filename = f"{safe_name}.tex"
    tex_filepath = os.path.join(output_dir, tex_filename)
    
    # Write the filled template to a .tex file
    print(f"💾 Saving LaTeX file: {tex_filepath}")
    with open(tex_filepath, 'w', encoding='utf-8') as f:
        f.write(tex_content)
    
    # Compile to PDF using pdflatex
    print(f"⚙️  Compiling PDF with pdflatex...")
    
    try:
        # Run pdflatex twice to ensure proper rendering of references
        for i in range(2):
            result = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "-output-directory", output_dir, tex_filepath],
                capture_output=True,
                text=True,
                timeout=120
            )
            
            if result.returncode != 0 and i == 1:
                print(f"⚠️  pdflatex warning/error (may still have generated PDF):")
                error_lines = result.stdout.split('\n')[-15:]
                for line in error_lines:
                    if line.strip():
                        print(f"   {line}")
        
        pdf_path = os.path.join(output_dir, f"{safe_name}.pdf")
        
        if os.path.exists(pdf_path):
            print(f"✅ PDF generated successfully: {pdf_path}")
            
            # Clean up auxiliary files
            cleanup_aux_files(safe_name, output_dir)
            
            return pdf_path
        else:
            print(f"❌ PDF was not generated. Check the .log file for errors.")
            log_path = os.path.join(output_dir, f"{safe_name}.log")
            if os.path.exists(log_path):
                print(f"   Log file available at: {log_path}")
            return None
            
    except subprocess.TimeoutExpired:
        print("❌ pdflatex timed out. Check if MiKTeX is installing packages.")
        return None
    except FileNotFoundError:
        print("❌ pdflatex not found. Make sure MiKTeX is installed and added to PATH.")
        return None


def cleanup_aux_files(base_name, output_dir=None):
    """Remove auxiliary files created by pdflatex."""
    if output_dir is None:
        output_dir = OUTPUT_DIR
        
    aux_extensions = ['.aux', '.log', '.out', '.toc', '.synctex.gz']
    
    for ext in aux_extensions:
        aux_file = os.path.join(output_dir, f"{base_name}{ext}")
        if os.path.exists(aux_file):
            os.remove(aux_file)
    
    print("🧹 Cleaned up auxiliary files.")


# ============ MAIN GENERATION ============


def select_resume_template(user_data):
    """
    Select resume template based on user preference or auto-select based on industry.
    
    Args:
        user_data: Dictionary containing user form data
        
    Returns:
        Path to selected LaTeX template file
    """
    # FORCED STANDARDIZATION: Always use the original Professional template
    # This ensures consistency with the clean high-end design you shared first.
    print(f"✨ Using standardized PROFESSIONAL template for all users")
    return RESUME_TEMPLATES["professional"]


def generate_resume(user_data):
    """Main function to generate a resume for a single user."""
    name = user_data.get("Full Name *", "Unknown")
    print(f"\n{'='*50}")
    print(f"📄 Generating resume for: {name}")
    print('='*50)
    
    # Initialize AI Analyzer for content expansion
    # Only use AI if requested (check if 'no-ai' is in command line)
    use_ai = "no-ai" not in [arg.lower() for arg in sys.argv]
    
    if use_ai:
        try:
            analyzer = ResumeAnalyzer()
            # PRO-STEP: AI-Enhanced Content Expansion
            user_data = analyzer.expand_content(user_data)
        except Exception as e:
            print(f"⚠️  AI initialization failed: {e}. Proceeding with original data.")
    else:
        print("⚡ Skipping AI content expansion (No-AI mode enabled).")

    # Step 1: Select appropriate template
    template_path = select_resume_template(user_data)
    
    # Step 2: Fill the selected template (includes dynamic section removal)
    filled_content = fill_template(user_data, template_path)
    
    # Step 3: Compile to PDF
    pdf_path = compile_to_pdf(filled_content, f"Resume_{name}")
    
    return pdf_path


# ============ COVER LETTER GENERATION ============

def select_cover_letter_template(industry):
    """Select appropriate cover letter template based on industry."""
    template_path = COVER_LETTER_TEMPLATES.get(industry, COVER_LETTER_TEMPLATES["General/Other"])
    print(f"📋 Selected template for industry: {industry}")
    return template_path


def fill_cover_letter_template(user_data):
    """Fill the cover letter template with user data."""
    # Get industry to select template
    industry = user_data.get("Industry/Job Type", "General/Other")
    template_path = select_cover_letter_template(industry)
    
    print(f"📝 Reading cover letter template: {template_path}")
    
    with open(template_path, 'r', encoding='utf-8') as f:
        template_content = f.read()
    
    filled_content = template_content
    
    # Replace each placeholder with corresponding data
    for sheet_column, placeholder in PLACEHOLDER_MAP.items():
        value = user_data.get(sheet_column, "")
        
        # Handle empty values
        if not value or str(value).strip() == "":
            # For cover letter specific fields, use more appropriate defaults
            if sheet_column == "Additional cover letter notes (optional)":
                value = ""  # Empty is fine for optional notes
            elif sheet_column == "Key achievements to highlight in cover letter":
                value = f"Demonstrated strong performance in {user_data.get('Degree *', 'my studies')} and practical projects."
            elif sheet_column == "Why are you interested in this company?":
                value = "I am impressed by your organization's reputation and growth in the industry."
            else:
                value = "N/A"
        
        # Escape special LaTeX characters
        escaped_value = escape_latex(value)
        
        filled_content = filled_content.replace(placeholder, escaped_value)
    
    return filled_content


def generate_cover_letter(user_data):
    """Main function to generate a cover letter for a single user."""
    name = user_data.get("Full Name *", "Unknown")
    company = user_data.get("Target Company Name", "Company")
    position = user_data.get("Target Position/Job Title", "Position")
    
    print(f"\n{'='*50}")
    print(f"📝 Generating cover letter for: {name}")
    print(f"   Company: {company}")
    print(f"   Position: {position}")
    print('='*50)
    
    # Step 1: Fill the template
    filled_content = fill_cover_letter_template(user_data)
    
    # Step 2: Compile to PDF
    filename = f"CoverLetter_{name}_{company}_{position}"
    # Clean the filename more aggressively
    filename = "".join(c for c in filename if c.isalnum() or c in (' ', '-', '_')).strip()
    filename = filename.replace(' ', '_')
    
    pdf_path = compile_to_pdf(filled_content, filename, output_dir=COVER_LETTER_DIR)
    
    return pdf_path


# ============ BUSINESS CARD GENERATION ============

def fill_business_card_template(user_data):
    """Fill the business card template with user data."""
    print(f"📝 Reading business card template: {BUSINESS_CARD_TEMPLATE}")
    
    with open(BUSINESS_CARD_TEMPLATE, 'r', encoding='utf-8') as f:
        template_content = f.read()
    
    # Map user data to simple placeholders in the business card template
    # Business card uses simpler placeholders: FULLNAME, ROLE, etc.
    
    # Get role - prioritize actual role, then target position
    role = user_data.get("Role", "")
    if not role or role.strip() == "":
        role = user_data.get("Target Position/Job Title", "Professional")
    
    # Get company name
    company = user_data.get("Company Name", "")
    if not company or company.strip() == "":
        company = user_data.get("Target Company Name", "")
    
    # Create a professional tagline from the summary if available
    summary = user_data.get("Professional Summary / Career Objective", "")
    tagline = ""
    if summary and len(summary) > 10:
        # Take first sentence or first 60 characters
        tagline = summary.split('.')[0][:60]
        if len(summary.split('.')[0]) > 60:
            tagline += "..."
    else:
        tagline = "Building innovative solutions with technology"
    
    # Format website - clean up if full URL provided
    website = user_data.get("Website", user_data.get("LinkedIn Profile URL", "#"))
    if website.startswith("http"):
        # Clean the URL for display
        website_display = website.replace("https://", "").replace("http://", "").split('/')[0]
    else:
        website_display = website
    
    replacements = {
        "FULLNAME": user_data.get("Full Name *", "N/A"),
        "ROLE": role,
        "COMPANYNAME": company if company else "",
        "PHONE": user_data.get("Phone Number", "N/A"),
        "EMAIL": user_data.get("Email *", "N/A"),
        "LINKEDIN": user_data.get("LinkedIn Profile URL", "#"),
        "GITHUB": user_data.get("GitHub Profile URL", "#"),
        "WEBSITE": website_display,
        "ADDRESS": user_data.get("Address", "Location available on request"),
        "TAGLINE": tagline,
    }
    
    filled_content = template_content
    for placeholder, value in replacements.items():
        # Escape special LaTeX characters
        escaped_value = escape_latex(str(value))
        filled_content = filled_content.replace(placeholder, escaped_value)
    
    return filled_content


def generate_business_card(user_data):
    """Main function to generate a business card for a single user."""
    name = user_data.get("Full Name *", "Unknown")
    
    print(f"\n{'='*50}")
    print(f"🎴 Generating business card for: {name}")
    print('='*50)
    
    # Step 1: Fill the template
    filled_content = fill_business_card_template(user_data)
    
    # Step 2: Compile to PDF
    filename = f"BusinessCard_{name}"
    # Clean the filename
    filename = "".join(c for c in filename if c.isalnum() or c in (' ', '-', '_')).strip()
    filename = filename.replace(' ', '_')
    
    pdf_path = compile_to_pdf(filled_content, filename, output_dir=BUSINESS_CARD_DIR)
    
    return pdf_path



def main():
    """Main entry point."""
    print("\n" + "="*70)
    print("🚀 AI RESUME BUILDER - Smart Resume Generation")
    print("="*70 + "\n")
    
    # Load tracking log
    tracking_log = load_tracking_log()
    already_processed = len(tracking_log["processed_entries"])
    
    # Initialize Email Sender
    email_sender = EmailSender()
    
    print(f"📋 Previously processed entries: {already_processed}")
    
    # Fetch data from Google Sheets
    responses = fetch_google_sheets_data()
    
    if not responses:
        print("⚠️  No responses found in the Google Sheet.")
        show_tracking_summary(tracking_log)
        return
    
    # Filter out already processed entries
    new_entries = []
    for user_data in responses:
        entry_id = generate_entry_id(user_data)
        if not is_already_processed(entry_id, tracking_log):
            new_entries.append((entry_id, user_data))
    
    if not new_entries:
        print("✨ All entries have already been processed! No new submissions found.")
        show_tracking_summary(tracking_log)
        return
    
    print(f"🆕 New entries to process: {len(new_entries)}")
    
    # Generate resume for each NEW response
    successful = 0
    failed = 0
    
    for i, (entry_id, user_data) in enumerate(new_entries, 1):
        print(f"\n📋 Processing new entry {i}/{len(new_entries)}...")
        
        try:
            # Always generate resume
            pdf_path = generate_resume(user_data)
            
            # Check if user wants cover letter
            want_cover_letter = str(user_data.get("Enable Cover Letter?", "")).strip().upper()
            cover_letter_path = None
            
            if want_cover_letter == "YES":
                # Check if required cover letter fields are provided
                if user_data.get("Target Company Name") and user_data.get("Target Position/Job Title"):
                    cover_letter_path = generate_cover_letter(user_data)
                    if cover_letter_path:
                        print(f"✅ Cover letter generated: {cover_letter_path}")
                else:
                    print("⚠️  Cover letter requested but missing company/position info. Skipping cover letter.")
            
            # Check if user wants business card
            want_business_card = str(user_data.get("Enable Business Card?", "")).strip().upper()
            business_card_path = None
            
            if want_business_card == "YES":
                business_card_path = generate_business_card(user_data)
                if business_card_path:
                    print(f"✅ Business card generated: {business_card_path}")
            
            if pdf_path:
                # Prepare all attachments for email
                attachments = [pdf_path]
                if cover_letter_path: attachments.append(cover_letter_path)
                if business_card_path: attachments.append(business_card_path)
                
                # Send Email
                email_sent = email_sender.send_resume_email(user_data, attachments)
                
                # Add to tracking log
                tracking_log = add_to_tracking_log(tracking_log, entry_id, user_data, pdf_path, cover_letter_path, business_card_path)
                
                # Update email status in the last entry
                tracking_log["resume_history"][-1]["email_sent"] = email_sent
                
                save_tracking_log(tracking_log)
                successful += 1
            else:
                failed += 1
        except Exception as e:
            print(f"❌ Error generating resume: {e}")
            failed += 1
    
    # Summary
    print("\n" + "="*70)
    print("📊 GENERATION SUMMARY")
    print("="*70)
    print(f"🆕 New entries processed: {len(new_entries)}")
    print(f"✅ Successful: {successful}")
    print(f"❌ Failed: {failed}")
    print(f"📁 Output directory: {os.path.abspath(OUTPUT_DIR)}")
    
    # Show full tracking dashboard
    show_tracking_summary(tracking_log)

def show_history():
    """Standalone function to view resume generation history."""
    print("\n" + "="*70)
    print("📜 RESUME GENERATION HISTORY")
    print("="*70)
    
    tracking_log = load_tracking_log()
    show_tracking_summary(tracking_log)
    
    # Show detailed history
    history = tracking_log.get("resume_history", [])
    if history:
        print("\n📋 DETAILED HISTORY:\n")
        for entry in history:
            print(f"  👤 {entry.get('name', 'Unknown')}")
            print(f"     📧 Email: {entry.get('email', 'N/A')}")
            print(f"     📞 Phone: {entry.get('phone', 'N/A')}")
            print(f"     📅 Form Submitted: {entry.get('form_timestamp', 'N/A')}")
            print(f"     🕐 PDF Generated: {entry.get('pdf_generated_at', 'N/A')}")
            print(f"     📄 File: {entry.get('pdf_path', 'N/A')}")
            print()

def send_pending_emails():
    """Scan history and send emails that haven't been sent yet."""
    print("\n" + "="*70)
    print("📧 SENDING PENDING EMAILS")
    print("="*70)
    
    tracking_log = load_tracking_log()
    history = tracking_log.get("resume_history", [])
    
    if not history:
        print("📭 No resume history found.")
        return
        
    pending = [entry for entry in history if not entry.get("email_sent")]
    
    if not pending:
        print("✨ All resumes have already been emailed!")
        return
        
    print(f"📧 Found {len(pending)} pending emails to send.\n")
    
    email_sender = EmailSender()
    successful = 0
    failed = 0
    
    for i, entry in enumerate(pending, 1):
        name = entry.get("name", "Unknown")
        email = entry.get("email", "")
        print(f"[{i}/{len(pending)}] Processing: {name} ({email})")
        
        # Collect existing attachments
        attachments = []
        possible_paths = [
            entry.get("pdf_path"),
            entry.get("cover_letter_path"),
            entry.get("business_card_path")
        ]
        
        for p in possible_paths:
            if p and os.path.exists(p):
                attachments.append(p)
                
        if not email or "@" not in email:
            print(f"❌ Invalid email address: {email}. Skipping.")
            failed += 1
            continue
            
        if not attachments:
            print(f"❌ No PDF files found for {name}. Skipping.")
            failed += 1
            continue
            
        # Prepare user_data for EmailSender (needs 'Email *' and 'Full Name *')
        user_data = {
            "Full Name *": name,
            "Email *": email
        }
        
        success = email_sender.send_resume_email(user_data, attachments)
        
        if success:
            # Update the specific entry in the full history list
            for full_entry in history:
                if full_entry.get("id") == entry.get("id"):
                    full_entry["email_sent"] = True
                    break
            successful += 1
        else:
            failed += 1
        
        # Brief pause between emails
        import time
        time.sleep(1)
            
    # Save updated tracking log
    save_tracking_log(tracking_log)
    
    print("\n" + "="*70)
    print("📊 EMAIL SUMMARY")
    print("="*70)
    print(f"✅ Successful: {successful}")
    print(f"❌ Failed: {failed}")
    print("="*70)


def resend_resumes():
    """Select specific users from the sheet and re-send their resumes."""
    print("\n" + "="*70)
    print("🔄 RESUME RE-SEND ASSISTANT")
    print("="*70)
    
    # 1. Fetch data
    all_rows = fetch_google_sheets_data()
    if not all_rows:
        return
        
    # 2. Display numbered list
    print(f"{'S.No':<6} {'Name':<25} {'Email':<30}")
    print("-" * 65)
    for i, row in enumerate(all_rows, 1):
        name = row.get("Full Name *", "Unknown")[:24]
        email = row.get("Email *", "N/A")[:29]
        print(f"{i:<6} {name:<25} {email:<30}")
    
    # 3. Get user selection
    print("\n" + "-" * 70)
    selection = input("\nEnter the Serial Numbers to re-send (e.g., '1' or '1, 3, 5') or 'q' to quit: ")
    
    if selection.lower() == 'q':
        return
        
    try:
        # Parse selection
        indices = [int(x.strip()) - 1 for x in selection.split(",")]
        selected_rows = [all_rows[i] for i in indices if 0 <= i < len(all_rows)]
        
        if not selected_rows:
            print("❌ No valid selections made.")
            return
            
        print(f"\n♻️  Re-processing {len(selected_rows)} selected entries...")
        
        # 4. Process selected rows
        tracking_log = load_tracking_log()
        email_sender = EmailSender()
        
        for row in selected_rows:
            name = row.get("Full Name *", "Unknown")
            # Always use the current template logic (standardized)
            pdf_path = generate_resume(row)
            
            if pdf_path:
                print(f"✅ Re-generated resume for {name}")
                # Send email
                success = email_sender.send_resume_email(row, [pdf_path])
                if success:
                    print(f"📧 Re-sent email to {row.get('Email *')}")
                    # Update tracking (since it's a resend, we don't necessarily need to add a new ID, 
                    # but we mark the email as sent in history if found)
                    for entry in tracking_log["resume_history"]:
                        if entry.get("email") == row.get("Email *"):
                            entry["email_sent"] = True
                            entry["pdf_path"] = pdf_path
                            break
                else:
                    print(f"❌ Failed to send email to {name}")
            else:
                print(f"❌ Failed to generate resume for {name}")
                
        save_tracking_log(tracking_log)
        print("\n✨ Selected resumes have been re-processed and sent!")
        
    except ValueError:
        print("❌ Invalid input. Please enter numbers separated by commas.")
    except Exception as e:
        print(f"❌ An error occurred: {e}")


def reset_tracking():
    """Reset the tracking log (use with caution!)."""
    confirm = input("⚠️  This will reset ALL tracking data. Type 'RESET' to confirm: ")
    if confirm == "RESET":
        save_tracking_log({"processed_entries": [], "resume_history": []})
        print("✅ Tracking log has been reset.")
    else:
        print("❌ Reset cancelled.")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        if command == "history":
            show_history()
        elif command == "reset":
            reset_tracking()
        elif command == "email":
            send_pending_emails()
        elif command == "no-ai":
            main() # main() will handle the 'no-ai' check via sys.argv
        elif command == "resend":
            resend_resumes()
        else:
            print(f"Unknown command: {command}")
            print("Available commands: history, reset, email, no-ai, resend")
    else:
        main()
