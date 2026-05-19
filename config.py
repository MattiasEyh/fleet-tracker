import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
    TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
    TWILIO_WHATSAPP_FROM = os.getenv("TWILIO_WHATSAPP_FROM", "+14155238886")
    VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "fleet_verify_token")

    GOOGLE_SHEET_ID = os.getenv("GOOGLE_SHEET_ID")
    GOOGLE_CREDENTIALS_FILE = os.getenv("GOOGLE_CREDENTIALS_FILE", "credentials.json")

    BREVO_API_KEY = os.getenv("BREVO_API_KEY")
    BREVO_SENDER_EMAIL = os.getenv("BREVO_SENDER_EMAIL")
    GARAGE_FORD_EMAIL = os.getenv("GARAGE_FORD_EMAIL")
    GARAGE_OTHER_EMAIL = os.getenv("GARAGE_OTHER_EMAIL")
    COMPANY_NAME = os.getenv("COMPANY_NAME", "Mon Entreprise")

    PORT = int(os.getenv("PORT", 5000))
