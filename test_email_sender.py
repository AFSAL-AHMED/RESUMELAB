import os
import sys
from email_sender import EmailSender

def test_smtp_configuration():
    """Test if SMTP credentials are set and try to send a test email."""
    print("🧪 Testing SMTP Configuration...")
    
    sender = EmailSender()
    
    # Check enviroment variables
    missing = []
    if not sender.sender_email: missing.append("SMTP_EMAIL")
    if not sender.sender_password: missing.append("SMTP_PASSWORD")
    
    if missing:
        print(f"❌ Missing environment variables: {', '.join(missing)}")
        print("💡 Please update your .env file with your credentials.")
        return False
        
    print(f"✅ Credentials found for: {sender.sender_email}")
    
    # Simple test data
    test_user = {
        "Full Name *": "Verification Test",
        "Email *": sender.sender_email  # Send to self for testing
    }
    
    print(f"📧 Sending a test email to {sender.sender_email}...")
    success = sender.send_resume_email(test_user, [])
    
    if success:
        print("\n🎉 SUCCESS! Your SMTP setup is working correctly.")
        print("Check your inbox (and spam folder) for the test email.")
    else:
        print("\n❌ FAILED! Please check your credentials and App Password settings.")
        print("Refer to EMAIL_SETUP.md for troubleshooting.")
        
    return success

if __name__ == "__main__":
    test_smtp_configuration()
