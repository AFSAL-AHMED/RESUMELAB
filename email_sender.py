import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class EmailSender:
    """Handles sending automated emails with resume attachments."""
    
    def __init__(self):
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", 587))
        self.sender_email = os.getenv("SMTP_EMAIL")
        self.sender_password = os.getenv("SMTP_PASSWORD")
        
    def send_resume_email(self, user_data, attachment_paths):
        """
        Send an email to the user with their generated documents attached.
        
        Args:
            user_data (dict): Dictionary containing user info (must have 'Email *' and 'Full Name *')
            attachment_paths (list): List of absolute paths to PDFs to attach
        """
        recipient_email = user_data.get("Email *")
        user_name = user_data.get("Full Name *", "Candidate")
        
        if not recipient_email:
            print(f"⚠️  No email address found for {user_name}. Skipping email.")
            return False
            
        if not self.sender_email or not self.sender_password:
            print("⚠️  SMTP credentials not configured in .env. Skipping email.")
            return False

        # Create message
        message = MIMEMultipart()
        message["From"] = f"Resume Automation System <{self.sender_email}>"
        message["To"] = recipient_email
        message["Subject"] = f"Your Professional Documents - {user_name}"

        # Email Body
        body = f"""
Hello {user_name},

Thank you for using the AI Resume Builder! 

Please find your professional documents attached to this email. We have generated your:
- Professional Resume (ATS-Optimized)
"""
        # Dynamically update body based on attachments
        for path in attachment_paths:
            if "CoverLetter" in path:
                body += "- Personalized Cover Letter\n"
            if "BusinessCard" in path:
                body += "- Professional Business Card\n"

        body += """
Best of luck with your career goals!

Regards,
Resume Automation Team
"""
        message.attach(MIMEText(body, "plain"))

        # Attach documents
        for file_path in attachment_paths:
            if file_path and os.path.exists(file_path):
                filename = os.path.basename(file_path)
                try:
                    with open(file_path, "rb") as attachment:
                        part = MIMEBase("application", "octet-stream")
                        part.set_payload(attachment.read())
                    
                    encoders.encode_base64(part)
                    part.add_header(
                        "Content-Disposition",
                        f"attachment; filename= {filename}",
                    )
                    message.attach(part)
                except Exception as e:
                    print(f"❌ Could not attach file {filename}: {e}")

        # Connect and send
        try:
            print(f"📧 Sending email to {recipient_email}...")
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()  # Secure the connection
            server.login(self.sender_email, self.sender_password)
            server.send_message(message)
            server.quit()
            print(f"✅ Email sent successfully to {recipient_email}!")
            return True
        except Exception as e:
            print(f"❌ Failed to send email to {recipient_email}: {e}")
            return False

if __name__ == "__main__":
    # Quick standalone test
    test_user = {
        "Full Name *": "Test User",
        "Email *": "test@example.com"
    }
    sender = EmailSender()
    # This will fail unless .env is configured, which is expected for a fresh setup
    sender.send_resume_email(test_user, [])
