import os
import sys
import smtplib
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'taskpulse.settings')
django.setup()

from django.conf import settings

def mask_email(email):
    if not email or '@' not in email:
        return email
    name, domain = email.split('@', 1)
    if len(name) <= 2:
        masked_name = name[0] + '*'
    else:
        masked_name = name[0] + '*' * (len(name) - 2) + name[-1]
    return f"{masked_name}@{domain}"

def run_diagnostic():
    print("=== TASKPULSE SMTP DIAGNOSTIC ===")
    print(f"EMAIL_BACKEND: {settings.EMAIL_BACKEND}")
    print(f"EMAIL_HOST:    {settings.EMAIL_HOST}")
    print(f"EMAIL_PORT:    {settings.EMAIL_PORT}")
    print(f"EMAIL_USE_TLS: {settings.EMAIL_USE_TLS}")
    print(f"EMAIL_USE_SSL: {settings.EMAIL_USE_SSL}")
    
    user = settings.EMAIL_HOST_USER
    pwd = settings.EMAIL_HOST_PASSWORD
    from_email = settings.DEFAULT_FROM_EMAIL
    
    print(f"EMAIL_HOST_USER:    '{mask_email(user)}'")
    print(f"DEFAULT_FROM_EMAIL: '{mask_email(from_email)}'")
    
    if not pwd:
        print("EMAIL_HOST_PASSWORD: [EMPTY / NOT SET]")
    elif pwd == 'your_16_digit_app_password':
        print("EMAIL_HOST_PASSWORD: [PLACEHOLDER DETECTED - Please replace with real App Password in .env]")
    else:
        print(f"EMAIL_HOST_PASSWORD: [LOADED] (Length: {len(pwd)} chars)")

    if not user or user == 'your_email@gmail.com' or not pwd or pwd == 'your_16_digit_app_password':
        print("\n--> ACTION REQUIRED: Please edit .env with your real Gmail address and 16-character App Password.")
        return

    print("\n--- ATTEMPTING SMTP AUTHENTICATION TEST ---")
    try:
        server = smtplib.SMTP(settings.EMAIL_HOST, settings.EMAIL_PORT, timeout=10)
        if settings.EMAIL_USE_TLS:
            server.starttls()
        server.login(user, pwd)
        print("--> SUCCESS: SMTP Authentication succeeded! Credentials are valid.")
        server.quit()
    except smtplib.SMTPAuthenticationError as e:
        print(f"--> ERROR 535 Bad Credentials: {e.smtp_code} {e.smtp_error.decode('utf-8', errors='ignore')}")
        print("\nCommon Reasons for 535 Bad Credentials:")
        print("1. You used your regular Gmail password instead of a 16-character App Password.")
        print("2. 2-Step Verification is not enabled on your Google Account.")
        print("3. Typo in EMAIL_HOST_USER email address.")
    except Exception as e:
        print(f"--> SMTP CONNECTION ERROR: {str(e)}")

if __name__ == '__main__':
    run_diagnostic()
