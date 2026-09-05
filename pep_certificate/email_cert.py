"""
Certificate-specific email sender.
Wraps the existing SMTP infrastructure from email_sender.py.
"""
import sys
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from pathlib import Path

# Allow importing from parent package
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from email_sender import EmailSender   # reuses SMTP config from .env

LINKEDIN_CAPTION = """
─────────────────────────────────────
📢 Ready-to-post LinkedIn Caption:

🎓 Thrilled to receive my {cert_type} Certificate from the AI/ML Placement Empowerment Program 2026!

This program gave me hands-on exposure to Artificial Intelligence and Machine Learning concepts that will shape my career journey.

#AIML #MachineLearning #ArtificialIntelligence #PEP2026 #LearningJourney
─────────────────────────────────────
"""


def send_certificate_email(student: dict, cert_path: Path) -> bool:
    """
    Send the certificate PDF to the student via email.
    Returns True if successful.
    """
    sender = EmailSender()

    name      = student.get("name", "Student")
    email     = student.get("email", "")
    cert_type = student.get("cert_type", "Completion")
    cert_id   = student.get("cert_id", "")

    if not email:
        print(f"   ⚠️  No email for {name}. Skipping.")
        return False
    if not sender.sender_email or not sender.sender_password:
        print("   ⚠️  SMTP not configured. Skipping email.")
        return False

    # Build message
    msg = MIMEMultipart()
    msg["From"]    = f"AI/ML PEP Program <{sender.sender_email}>"
    msg["To"]      = email
    msg["Subject"] = f"🎓 Your AI/ML PEP Certificate is Here! — {name}"

    body = (
        f"Dear {name},\n\n"
        f"Congratulations! 🎉\n\n"
        f"We are delighted to present your **{cert_type} Certificate** for the "
        f"AI/ML Placement Empowerment Program 2026.\n\n"
        f"Your Certificate ID: {cert_id}\n"
        f"You can verify this certificate online using your Certificate ID.\n\n"
        + LINKEDIN_CAPTION.format(cert_type=cert_type) +
        f"\nKeep learning and keep growing!\n\n"
        f"Warm regards,\n"
        f"AI/ML PEP Program Team\n"
    )
    msg.attach(MIMEText(body, "plain"))

    # Attach certificate PDF
    if cert_path and cert_path.exists():
        with open(cert_path, "rb") as f:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header("Content-Disposition",
                        f"attachment; filename={cert_path.name}")
        msg.attach(part)
    else:
        print(f"   ⚠️  Certificate file not found: {cert_path}")

    # Send
    try:
        server = smtplib.SMTP(sender.smtp_server, sender.smtp_port)
        server.starttls()
        server.login(sender.sender_email, sender.sender_password)
        server.send_message(msg)
        server.quit()
        print(f"   📧 Email sent → {email}")
        return True
    except Exception as e:
        print(f"   ❌ Email failed for {name}: {e}")
        return False
