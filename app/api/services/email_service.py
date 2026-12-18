import logging
import smtplib
import threading
from email.message import EmailMessage

from app.core.config import smtp_settings

log = logging.getLogger(__name__)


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
