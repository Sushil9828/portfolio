"""
Email service for contact form - sends to admin
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import MAIL_ENABLED, ADMIN_EMAIL, SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD


def send_contact_email(name, email, company, message):
    """Send contact form submission to admin email."""
    if not MAIL_ENABLED:
        return False, "Email not configured. Set MAIL_ENABLED=true and SMTP_* env vars."

    msg = MIMEMultipart()
    msg['Subject'] = f"[Portfolio] Contact from {name}"
    msg['From'] = SMTP_USER
    msg['To'] = ADMIN_EMAIL

    body = f"""
New contact form submission from your Team Portfolio website:

Name: {name}
Email: {email}
Company: {company or 'N/A'}

Message:
{message}

---
Reply directly to {email} to respond.
"""
    msg.attach(MIMEText(body, 'plain'))

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            if SMTP_USER and SMTP_PASSWORD:
                server.login(SMTP_USER, SMTP_PASSWORD)
            server.sendmail(SMTP_USER, ADMIN_EMAIL, msg.as_string())
        return True, "Email sent"
    except Exception as e:
        return False, str(e)
