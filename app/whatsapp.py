import logging

from twilio.rest import Client

logger = logging.getLogger(__name__)


class WhatsAppClient:
    def __init__(self, config):
        self.client = Client(config.TWILIO_ACCOUNT_SID, config.TWILIO_AUTH_TOKEN)
        self.from_number = f"whatsapp:{config.TWILIO_WHATSAPP_FROM}"

    def send_message(self, to: str, text: str) -> str:
        # to est au format E.164 ex: 33612345678 → on ajoute whatsapp:+
        to_formatted = f"whatsapp:+{to.lstrip('+')}"
        msg = self.client.messages.create(
            body=text,
            from_=self.from_number,
            to=to_formatted,
        )
        logger.info("Message sent to %s: %s", to_formatted, msg.sid)
        return msg.sid
