# Business Card Generation - Testing Script (Updated)
# This script tests the NEW business card design with comprehensive data

import sys
import os

# Enhanced test data with all new fields
test_user_data = {
    "Full Name *": "Sarah Johnson",
    "Email *": "sarah.johnson@techcorp.com",
    "Phone Number": "+1 (555) 987-6543",
    "LinkedIn Profile URL": "https://linkedin.com/in/sarahjohnson",
    "GitHub Profile URL": "https://github.com/sarahj",
    "Role": "Senior Full Stack Developer",
    "Company Name": "TechCorp Solutions",
    "Address": "123 Innovation Drive, San Francisco, CA 94105",
    "Website": "https://sarahjohnson.dev",
    "Professional Summary / Career Objective": "Passionate software engineer with 5+ years of experience building scalable web applications. Specializing in React, Node.js, and cloud architecture.",
    "Enable Business Card?": "YES"
}

# Import functions from main
sys.path.insert(0, os.path.dirname(__file__))
from main import generate_business_card

print("=" * 70)
print("TESTING NEW DOUBLE-SIDED BUSINESS CARD DESIGN")
print("=" * 70)
print("\nTest Data:")
for key, value in test_user_data.items():
    if len(str(value)) > 50:
        print(f"  {key}: {str(value)[:50]}...")
    else:
        print(f"  {key}: {value}")

try:
    pdf_path = generate_business_card(test_user_data)
    if pdf_path and os.path.exists(pdf_path):
        print(f"\n✅ SUCCESS! Business card generated at: {pdf_path}")
        print(f"   File size: {os.path.getsize(pdf_path)} bytes")
        print(f"\n   This is a DOUBLE-SIDED card with:")
        print(f"   - Front: Name, title, company with modern gradient design")
        print(f"   - Back: All contact information including address")
    else:
        print("\n❌ FAILED: PDF was not generated")
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
