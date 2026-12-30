from App.config import get_settings
from App.notifications.notifier import EmailNotifier

settings = get_settings()

notifier = EmailNotifier(
    host=settings.smtp_host,
    port=settings.smtp_port,
    sender=settings.email_from,
)

notifier.send(
    to="eva.sol@example.com",
    subject="¿Vas a venir a tu cita?",
    body="Hola Eva, tu cita es mañana a las 2:00 p. m.",
)
