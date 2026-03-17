import os
import getpass

def setup_email():
    print("==========================================")
    print("📧 Email Notification Setup (Gmail)")
    print("==========================================")
    print("To send emails, you need a Gmail account and an App Password.")
    print("1. Go to https://myaccount.google.com/security")
    print("2. Enable 2-Step Verification")
    print("3. Search for 'App passwords' and create one")
    print("==========================================\n")

    email = input("Enter your Gmail address: ").strip()
    password = getpass.getpass("Enter your Gmail App Password (hidden): ").strip()

    if not email or not password:
        print("❌ Error: Email and password are required.")
        return

    env_content = f"EMAIL_USER={email}\nEMAIL_PASS={password}\n"
    
    with open('.env', 'w') as f:
        f.write(env_content)
    
    print("\n✅ Success! Credentials saved to .env file.")
    print("Please restart the application to enable email alerts.")

if __name__ == "__main__":
    setup_email()
