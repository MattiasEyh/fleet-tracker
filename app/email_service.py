import logging
import smtplib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

logger = logging.getLogger(__name__)


class EmailService:
    def __init__(self, config):
        self.gmail_user = config.GMAIL_USER
        self.gmail_password = config.GMAIL_PASSWORD
        self.company_name = config.COMPANY_NAME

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

        msg = MIMEMultipart()
        msg["From"] = self.gmail_user
        msg["To"] = to
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain", "utf-8"))

        try:
            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                server.login(self.gmail_user, self.gmail_password)
                server.send_message(msg)
            logger.info("Maintenance email sent to %s for %s", to, vehicle)
        except smtplib.SMTPException as e:
            logger.error("Failed to send email to %s: %s", to, e)
            raise
