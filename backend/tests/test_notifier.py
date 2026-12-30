from email.message import EmailMessage
from typing import ClassVar, Self

import pytest

from App.notifications import notifier as notifier_module
from App.notifications.notifier import EmailNotifier, Notifier

HOST = "smtp.test"
PORT = 2525
SENDER = "agenda@example.com"


class FakeSMTP:
    """Servidor falso: guarda la conexión y los mensajes, no envía nada."""

    connections: ClassVar[list[tuple[str, int]]] = []
    messages: ClassVar[list[EmailMessage]] = []

    def __init__(self, host: str, port: int) -> None:
        self.connections.append((host, port))

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *args: object) -> None:
        pass

    def send_message(self, message: EmailMessage) -> None:
        self.messages.append(message)


@pytest.fixture
def smtp(monkeypatch: pytest.MonkeyPatch) -> type[FakeSMTP]:
    monkeypatch.setattr(FakeSMTP, "connections", [])
    monkeypatch.setattr(FakeSMTP, "messages", [])
    monkeypatch.setattr(notifier_module.smtplib, "SMTP", FakeSMTP)
    return FakeSMTP


def send(*, subject: str = "Tu cita", body: str = "Hola Eva") -> None:
    notifier = EmailNotifier(host=HOST, port=PORT, sender=SENDER)
    notifier.send(to="eva@example.com", subject=subject, body=body)


def test_notifier_is_only_a_contract():
    with pytest.raises(TypeError):
        Notifier()  # type: ignore[abstract]


def test_email_goes_to_the_configured_server(smtp: type[FakeSMTP]):
    send()

    assert smtp.connections == [(HOST, PORT)]


def test_email_has_sender_recipient_and_subject(smtp: type[FakeSMTP]):
    send(subject="¿Vas a venir?")

    [message] = smtp.messages
    assert message["From"] == SENDER
    assert message["To"] == "eva@example.com"
    assert message["Subject"] == "¿Vas a venir?"


def test_email_body_keeps_accents(smtp: type[FakeSMTP]):
    send(body="Tu cita es mañana")

    [message] = smtp.messages
    assert message.get_content().strip() == "Tu cita es mañana"


def test_subject_with_line_break_is_rejected(smtp: type[FakeSMTP]):
    """Un salto de línea permitiría colar otras cabeceras, como Bcc."""
    with pytest.raises(ValueError):
        send(subject="Hola\nBcc: otro@example.com")

    assert smtp.messages == []
