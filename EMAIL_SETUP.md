# Email Setup Guide (Gmail)

To use the automated email delivery system, you need to configure your Gmail account to allow SMTP connections.

## 🔒 Security: Using App Passwords

Since May 30, 2022, Google no longer supports "Less Secure Apps". You **must** create an **App Password** to use SMTP.

### Step-by-Step Instructions:

1.  Go to your [Google Account Settings](https://myaccount.google.com/).
2.  Navigate to **Security**.
3.  Ensure **2-Step Verification** is turned ON.
4.  Search for **"App Passwords"** in the top search bar.
5.  Select **"Select App"** -> Choose "Other (Custom name)".
6.  Name it: `Resume Automation System`.
7.  Click **Generate**.
8.  Copy the **16-character code** shown in the yellow box.

---

## ⚙️ Configuration

1.  Open your `.env` file in the project directory.
2.  Update the following fields:

```env
# SMTP Configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_EMAIL=your-email@gmail.com
SMTP_PASSWORD=xxxx xxxx xxxx xxxx  # <--- Paste your 16-character app password here
```

---

## 🚀 How it Works

Once configured, every time you run `python main.py`, the system will:
1.  Generate the Resume/Cover Letter/Business Card.
2.  Connect to Gmail.
3.  Send a professional email with all documents attached to the user's email address.
4.  Log the status in `resume_tracking.json`.

**Note:** If you are processing many resumes at once, the system will pause briefly between emails to avoid being flagged as spam.
