import smtplib
from email.message import EmailMessage

message = EmailMessage()
message["From"] = "agenda@example.com"
message["to"] = "eva.sol@example.com"
message["Subject"] = "¿Vas a venir a tu cita?"
message.set_content("Hola eva, tu cita es mañana a las 2:00 p.m.")

with smtplib.SMTP("localhost", 1025) as server:
    server.send_message(message)
