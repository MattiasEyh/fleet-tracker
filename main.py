import logging

from flask import Flask, jsonify, request

from app.conversation import ConversationManager
from app.email_service import EmailService
from app.scheduler import start_scheduler
from app.sheets import SheetsClient
from app.whatsapp import WhatsAppClient
from config import Config

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s – %(message)s",
)
logger = logging.getLogger(__name__)

try:
    config = Config()
    logger.info("Config loaded OK")
    whatsapp = WhatsAppClient(config)
    logger.info("WhatsApp client OK")
    sheets = SheetsClient(config)
    logger.info("Sheets client OK")
    email_service = EmailService(config)
    logger.info("Email service OK")
    conversation = ConversationManager(config, whatsapp, sheets, email_service)
    logger.info("App initialized OK")
except Exception as e:
    logger.exception("STARTUP ERROR: %s", e)
    raise

app = Flask(__name__)


# ── Webhook Twilio ─────────────────────────────────────────────────────────────

@app.post("/webhook")
def receive_webhook():
    """Twilio envoie les messages entrants en form-data."""
    try:
        phone = request.form.get("From", "")   # ex: whatsapp:+33612345678
        text = request.form.get("Body", "").strip()
        phone_clean = phone.replace("whatsapp:+", "").replace("whatsapp:", "")

        if phone_clean and text:
            logger.info("Message from %s: %s", phone_clean, text)
            conversation.handle_message(phone_clean, text)
    except Exception:
        logger.exception("Error processing webhook payload")

    # Twilio attend une réponse TwiML vide (pas de JSON)
    return '<?xml version="1.0" encoding="UTF-8"?><Response></Response>', 200, {
        "Content-Type": "text/xml"
    }


# ── Endpoints utilitaires (admin) ──────────────────────────────────────────────

@app.post("/admin/trigger-km")
def trigger_km():
    secret = request.headers.get("X-Admin-Secret", "")
    if secret != config.VERIFY_TOKEN:
        return jsonify({"error": "unauthorized"}), 403

    employees = sheets.get_all_employees()
    count = 0
    for emp in employees:
        phone = str(emp.get("Téléphone", "")).strip()
        if phone:
            conversation.start_km_collection(phone)
            count += 1
    return jsonify({"sent": count}), 200


@app.post("/test")
def test_post():
    """Diagnostic : reçoit un POST et retourne ce qu'il contient."""
    data = {
        "form": dict(request.form),
        "status": "received"
    }
    logger.info("Test POST received: %s", data)
    return jsonify(data), 200


@app.get("/health")
def health():
    return jsonify({"status": "ok"}), 200


# ── Démarrage ──────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    start_scheduler(sheets, conversation)
    app.run(host="0.0.0.0", port=config.PORT, debug=False)
