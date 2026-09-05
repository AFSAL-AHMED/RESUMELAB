import main
import os

print("Fetching latest response from Google Sheets...")
responses = main.fetch_google_sheets_data()
if not responses:
    print("No responses found.")
    exit()

# Find Sree Padhma Priya's response
latest_response = None
for r in reversed(responses):
    if "Sree Padhma Priya" in r.get("Full Name *", ""):
        latest_response = r.copy()
        break

if not latest_response:
    print("Could not find Sree Padhma Priya.")
    exit()

# Add mock project 2 and project 3 data for testing
latest_response["Project 2 Name (Optional)"] = "AI Video Generator"
latest_response["Tech Stack used (for project 2)"] = "Python, OpenCV, FFmpeg"
latest_response["project 2 Description"] = "Built an autonomous video generation tool that synthesizes talking avatars using advanced AI pipelines."
latest_response["Project Links (Live URL or GitHub Repository for Project 2)"] = "github.com/ai-video"

latest_response["Project 3 Name (Optional)"] = "Personal Finance Dashboard"
latest_response["Tech Stack used (for project 3)"] = "React, TailwindCSS, Firebase"
latest_response["project 3 Description"] = "Developed a real-time web application to track expenses and visualize spending habits over time."
latest_response["Project Links (Live URL or GitHub Repository for Project 3)"] = "demo-finance.io"

print(f"Latest response user: {latest_response.get('Full Name *', 'Unknown')}")

print("Generating resume without sending email...")
pdf_path = main.generate_resume(latest_response)
print(f"Resume generated at: {pdf_path}")
