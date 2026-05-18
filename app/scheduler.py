import logging

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

logger = logging.getLogger(__name__)


def _send_km_reminders(sheets, conversation_manager):
    try:
        employees = sheets.get_all_employees()
        logger.info("Sending bi-weekly km reminders to %d employees", len(employees))
        for emp in employees:
            phone = str(emp.get("Téléphone", "")).strip()
            if phone:
                try:
                    conversation_manager.start_km_collection(phone)
                except Exception:
                    logger.exception("Failed to send reminder to %s", phone)
    except Exception:
        logger.exception("Error during km reminder batch")


def start_scheduler(sheets, conversation_manager) -> BackgroundScheduler:
    scheduler = BackgroundScheduler(timezone="Europe/Paris")
    scheduler.add_job(
        func=_send_km_reminders,
        args=[sheets, conversation_manager],
        trigger=IntervalTrigger(weeks=2),
        id="km_reminder",
        name="Collecte kilométrage bimensuelle",
        replace_existing=True,
    )
    scheduler.start()
    logger.info("Scheduler started – km reminders every 2 weeks")
    return scheduler
