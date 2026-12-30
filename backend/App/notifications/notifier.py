import smtplib
from abc import ABC, abstractmethod
from email.message import EmailMessage


class Notifier(ABC):
    @abstractmethod
    def send(self, *, to: str, subject: str, body: str) -> None:
        pass


class EmailNotifier(Notifier):
    def __init__(self, *, host: str, port: int, sender: str) -> None:
        self.host = host
        self.port = port
        self.sender = sender

    def send(self, *, to: str, subject: str, body: str) -> None:
        message = EmailMessage()
        message["From"] = self.sender
        message["To"] = to
        message["Subject"] = subject
        message.set_content(body)

        with smtplib.SMTP(self.host, self.port) as server:
            server.send_message(message)
