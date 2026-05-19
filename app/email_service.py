import logging
from datetime import datetime

import resend

logger = logging.getLogger(__name__)


class EmailService:
    def __init__(self, config):
        resend.api_key = config.RESEND_API_KEY
        self.company_name = config.COMPANY_NAME
        self.sender = config.RESEND_SENDER  # ex: "Fleet Bot <onboarding@resend.dev>"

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
{self.company_name}
"""

        logger.info("Sending email to %s for %s...", to, vehicle)
        response = resend.Emails.send({
            "from": self.sender,
            "to": [to],
            "subject": subject,
            "text": body,
        })
        logger.info("Email sent, id: %s", response.get("id"))
