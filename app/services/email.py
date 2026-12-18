import logging
import os
import smtplib
import threading
from email.message import EmailMessage

from dotenv import load_dotenv

load_dotenv()

log = logging.getLogger(__name__)


def smtp_settings() -> dict | None:
    host = os.getenv("SMTP_HOST", "").strip()
    if not host:
        return None
    return {
        "host": host,
        "port": int(os.getenv("SMTP_PORT", "587")),
        "user": os.getenv("SMTP_USER", ""),
        "password": os.getenv("SMTP_PASSWORD", ""),
        "sender": os.getenv("SMTP_FROM") or os.getenv("SMTP_USER", ""),
        "tls": os.getenv("SMTP_TLS", "true").lower() != "false",
    }


def build_message(sender: str, recipient: str, subject: str,
                  body: str) -> EmailMessage:
    message = EmailMessage()
    message["From"] = sender
    message["To"] = recipient
    message["Subject"] = f"[RRM] {subject}"
    message.set_content(
        f"{body}\n\n"
        "Mesaj trimis automat de Research Resource Manager. "
        "Poti opri emailurile din pagina Profilul meu."
    )
    return message


def send_emails(recipients: list[str], subject: str, body: str) -> int:
    settings = smtp_settings()
    if settings is None or not recipients:
        return 0
    sent = 0
    try:
        with smtplib.SMTP(settings["host"], settings["port"],
                          timeout=10) as smtp:
            if settings["tls"]:
                smtp.starttls()
            if settings["user"]:
                smtp.login(settings["user"], settings["password"])
            for recipient in recipients:
                smtp.send_message(build_message(settings["sender"],
                                                recipient, subject, body))
                sent += 1
    except (OSError, smtplib.SMTPException) as error:
        log.warning("Emailul nu a putut fi trimis: %s", error)
    return sent


def send_in_background(recipients: list[str], subject: str,
                       body: str) -> None:
    if smtp_settings() is None or not recipients:
        return
    threading.Thread(target=send_emails, args=(recipients, subject, body),
                     daemon=True).start()
