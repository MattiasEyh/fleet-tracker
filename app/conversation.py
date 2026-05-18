import logging

logger = logging.getLogger(__name__)

# Mots-clés déclenchant le flux "signalement de problème"
PROBLEM_KEYWORDS = [
    "problème", "probleme", "pb", "panne", "incident", "défaut", "defaut",
    "cassé", "casse", "réparation", "reparation", "avarie", "bris",
    "pneu", "frein", "moteur", "batterie", "voyant", "fuite",
    "klaxon", "vitre", "porte", "clim", "chauffage", "crevaison",
    "huile", "fumée", "fumee", "bruit", "choc", "accident",
]


def _is_problem(text: str) -> bool:
    low = text.lower()
    return any(kw in low for kw in PROBLEM_KEYWORDS)


def _is_ford(vehicle: str) -> bool:
    return "ford" in vehicle.lower()


class ConversationManager:
    """
    Machine à états par numéro de téléphone.

    États possibles :
      idle                   – pas de conversation en cours
      km_awaiting_vehicle    – collecte km : attend le nom du véhicule
      km_awaiting_km         – collecte km : attend le nombre de km
      problem_awaiting_vehicle – incident : attend le nom du véhicule
    """

    def __init__(self, config, whatsapp, sheets, email_service):
        self.config = config
        self.whatsapp = whatsapp
        self.sheets = sheets
        self.email = email_service
        self._states: dict[str, dict] = {}

    # ── État ───────────────────────────────────────────────────────────────────

    def _get(self, phone: str) -> dict:
        return self._states.get(phone, {"state": "idle", "data": {}})

    def _set(self, phone: str, state: str, data: dict | None = None):
        self._states[phone] = {"state": state, "data": data or {}}

    def _clear(self, phone: str):
        self._states.pop(phone, None)

    # ── Point d'entrée principal ───────────────────────────────────────────────

    def handle_message(self, phone: str, text: str):
        s = self._get(phone)
        state = s["state"]
        data = s["data"]

        if state == "km_awaiting_vehicle":
            self._km_got_vehicle(phone, text, data)
        elif state == "km_awaiting_km":
            self._km_got_value(phone, text, data)
        elif state == "problem_awaiting_vehicle":
            self._problem_got_vehicle(phone, text, data)
        else:
            # Idle : on détecte si c'est un signalement de problème
            if _is_problem(text):
                self._problem_start(phone, text)
            else:
                self.whatsapp.send_message(
                    phone,
                    "Bonjour ! 👋\n\n"
                    "Si vous avez un *problème avec votre véhicule*, décrivez-le "
                    "et je m'en occupe immédiatement.\n\n"
                    "_(La collecte des kilométrages est envoyée automatiquement toutes les deux semaines.)_",
                )

    # ── Flux collecte kilométrage ──────────────────────────────────────────────

    def start_km_collection(self, phone: str):
        emp = self.sheets.get_employee(phone)
        name = emp.get("Nom", "") if emp else ""
        greeting = f"Bonjour {name} ! 👋" if name else "Bonjour ! 👋"

        self._set(phone, "km_awaiting_vehicle")
        self.whatsapp.send_message(
            phone,
            f"{greeting}\n\n"
            "C'est la collecte bimensuelle des kilométrages 🚛\n\n"
            "Quel véhicule conduisez-vous en ce moment ?\n"
            "_(ex : Ford Transit AB-123-CD)_",
        )

    def _km_got_vehicle(self, phone: str, text: str, data: dict):
        vehicle = text.strip()
        emp = self.sheets.get_employee(phone)
        data.update({"vehicle": vehicle, "employee": emp})
        self._set(phone, "km_awaiting_km", data)
        self.whatsapp.send_message(
            phone,
            f"Véhicule enregistré : *{vehicle}* ✅\n\n"
            "Combien de kilomètres avez-vous parcourus ces *deux dernières semaines* ?\n"
            "_(ex : 1250)_",
        )

    def _km_got_value(self, phone: str, text: str, data: dict):
        cleaned = text.strip().replace(" ", "").replace(",", ".")
        try:
            km = float(cleaned)
            if km < 0 or km > 50000:
                raise ValueError("hors plage")
        except ValueError:
            self.whatsapp.send_message(
                phone,
                "⚠️ Je n'ai pas compris ce nombre. Entrez uniquement le kilométrage (ex : 1250).",
            )
            return

        emp = data.get("employee") or {}
        name = emp.get("Nom", phone) if emp else phone
        vehicle = data["vehicle"]

        self.sheets.save_km(phone=phone, name=name, vehicle=vehicle, km=km)
        self._clear(phone)
        self.whatsapp.send_message(
            phone,
            f"✅ Merci ! J'ai bien enregistré *{int(km)} km* pour le véhicule *{vehicle}*.\n"
            "Bonne route ! 🛣️",
        )

    # ── Flux signalement de problème ───────────────────────────────────────────

    def _problem_start(self, phone: str, text: str):
        self._set(phone, "problem_awaiting_vehicle", {"problem": text})
        self.whatsapp.send_message(
            phone,
            f"J'ai bien noté votre signalement 🔧\n_{text}_\n\n"
            "Sur quel véhicule avez-vous ce problème ?\n"
            "_(ex : Ford Transit AB-123-CD)_",
        )

    def _problem_got_vehicle(self, phone: str, text: str, data: dict):
        vehicle = text.strip()
        problem = data["problem"]
        emp = self.sheets.get_employee(phone)
        name = emp.get("Nom", phone) if emp else phone

        ford = _is_ford(vehicle)
        garage_email = self.config.GARAGE_FORD_EMAIL if ford else self.config.GARAGE_OTHER_EMAIL
        garage_name = "Garage Ford" if ford else "Garage partenaire"

        try:
            self.email.send_maintenance_request(
                to=garage_email,
                employee_name=name,
                vehicle=vehicle,
                problem=problem,
                is_ford=ford,
            )
            email_ok = True
        except Exception:
            logger.exception("Email send failed")
            email_ok = False

        self.sheets.save_incident(
            phone=phone,
            name=name,
            vehicle=vehicle,
            problem=problem,
            garage=garage_name,
        )
        self._clear(phone)

        if email_ok:
            self.whatsapp.send_message(
                phone,
                f"✅ Signalement transmis au *{garage_name}* pour le véhicule *{vehicle}*.\n\n"
                f"Problème : _{problem}_\n\n"
                "Le garage va vous contacter pour fixer un rendez-vous. 🔧",
            )
        else:
            self.whatsapp.send_message(
                phone,
                f"⚠️ Votre signalement a été enregistré mais l'envoi de l'email au garage a échoué.\n"
                "Veuillez contacter le responsable de flotte directement.",
            )
