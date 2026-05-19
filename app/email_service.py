import logging
from datetime import datetime

import requests

logger = logging.getLogger(__name__)

BREVO_API_URL = "https://api.brevo.com/v3/smtp/email"


class EmailService:
    def __init__(self, config):
        self.api_key = config.BREVO_API_KEY
        self.sender_email = config.BREVO_SENDER_EMAIL
        self.sender_name = config.COMPANY_NAME

    def send_maintenance_request(
        self,
        to: str,
        employee_name: str,
        vehicle: str,
        problem: str,
        is_ford: bool,
    ):
        garage_name = "Garage Ford" if is_ford else "Garage partenaire"
        now = datetime.now().strftime("%d/%m/%Y à %H:%M")
        subject = f"Demande de rendez-vous – {vehicle} – {datetime.now().strftime('%d/%m/%Y')}"

        body = f"""\
Bonjour,

Nous vous contactons suite au signalement d'un problème sur l'un de nos véhicules.

═══════════════════════════════════════
 DÉTAILS DU SIGNALEMENT
═══════════════════════════════════════
 Véhicule  : {vehicle}
 Employé   : {employee_name}
 Date      : {now}
 Problème  : {problem}
═══════════════════════════════════════

Nous vous remercions de bien vouloir nous contacter afin de convenir
d'un rendez-vous pour la prise en charge du véhicule.

Cordialement,
{self.sender_name}
"""

        payload = {
            "sender": {"name": self.sender_name, "email": self.sender_email},
            "to": [{"email": to}],
            "subject": subject,
            "textContent": body,
        }
        headers = {
            "api-key": self.api_key,
            "Content-Type": "application/json",
        }

        logger.info("Sending email via Brevo to %s for %s...", to, vehicle)
        resp = requests.post(BREVO_API_URL, json=payload, headers=headers, timeout=15)
        resp.raise_for_status()
        logger.info("Email sent, message id: %s", resp.json().get("messageId"))
