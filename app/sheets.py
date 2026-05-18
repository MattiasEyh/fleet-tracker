import json
import logging
import os
from datetime import datetime

import gspread
from google.oauth2.service_account import Credentials

logger = logging.getLogger(__name__)

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

KM_HEADERS = ["Date", "Heure", "Téléphone", "Employé", "Véhicule", "Kilométrage", "Semaine"]
INCIDENT_HEADERS = ["Date", "Téléphone", "Employé", "Véhicule", "Problème", "Garage", "Statut"]
EMPLOYEE_HEADERS = ["Téléphone", "Nom", "Véhicule habituel"]


def _load_credentials(config) -> Credentials:
    # Priorité 1 : variable d'environnement contenant le JSON brut
    raw = os.getenv("GOOGLE_CREDENTIALS_JSON")
    if raw:
        info = json.loads(raw)
        return Credentials.from_service_account_info(info, scopes=SCOPES)
    # Priorité 2 : fichier local (développement)
    return Credentials.from_service_account_file(config.GOOGLE_CREDENTIALS_FILE, scopes=SCOPES)


class SheetsClient:
    def __init__(self, config):
        creds = _load_credentials(config)
        gc = gspread.authorize(creds)
        self.spreadsheet = gc.open_by_key(config.GOOGLE_SHEET_ID)
        self._ensure_worksheets()

    # ── Initialisation ─────────────────────────────────────────────────────────

    def _ensure_worksheets(self):
        existing = [ws.title for ws in self.spreadsheet.worksheets()]
        for title, headers in [
            ("Kilométrages", KM_HEADERS),
            ("Incidents", INCIDENT_HEADERS),
            ("Employés", EMPLOYEE_HEADERS),
        ]:
            if title not in existing:
                ws = self.spreadsheet.add_worksheet(title=title, rows=1000, cols=len(headers))
                ws.append_row(headers)
                logger.info("Created worksheet: %s", title)

    # ── Employés ───────────────────────────────────────────────────────────────

    def get_all_employees(self) -> list[dict]:
        ws = self.spreadsheet.worksheet("Employés")
        return ws.get_all_records()

    def get_employee(self, phone: str) -> dict | None:
        phone_clean = phone.lstrip("+")
        try:
            for emp in self.get_all_employees():
                stored = str(emp.get("Téléphone", "")).lstrip("+")
                if stored == phone_clean:
                    return emp
        except Exception as e:
            logger.warning("Could not fetch employee %s: %s", phone, e)
        return None

    # ── Kilométrages ───────────────────────────────────────────────────────────

    def save_km(self, phone: str, name: str, vehicle: str, km: float):
        ws = self.spreadsheet.worksheet("Kilométrages")
        now = datetime.now()
        ws.append_row([
            now.strftime("%d/%m/%Y"),
            now.strftime("%H:%M"),
            phone,
            name,
            vehicle,
            int(km),
            now.isocalendar()[1],
        ])
        logger.info("KM saved: %s km for %s (%s)", km, name, vehicle)

    # ── Incidents ──────────────────────────────────────────────────────────────

    def save_incident(self, phone: str, name: str, vehicle: str, problem: str, garage: str):
        ws = self.spreadsheet.worksheet("Incidents")
        now = datetime.now()
        ws.append_row([
            now.strftime("%d/%m/%Y %H:%M"),
            phone,
            name,
            vehicle,
            problem,
            garage,
            "Signalé",
        ])
        logger.info("Incident saved: %s / %s → %s", vehicle, problem, garage)
