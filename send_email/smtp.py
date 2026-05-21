import os
import smtplib


def _get_credentials() -> tuple[str, str]:
    user = os.environ.get("GMAIL_USER")
    password = os.environ.get("GMAIL_APP_PASSWORD")

    missing = [name for name, value in (
        ("GMAIL_USER", user),
        ("GMAIL_APP_PASSWORD", password),
    ) if not value]

    if missing:
        raise EnvironmentError(
            f"Faltan variables de entorno requeridas: {', '.join(missing)}. "
            "Define GMAIL_USER y GMAIL_APP_PASSWORD antes de ejecutar el envío."
        )

    return user, password


def dispatch(message, recipients: list[str] | None = None) -> None:
    """Conecta a Gmail SMTP y envía el mensaje MIME a todos los destinatarios."""
    user, password = _get_credentials()
    message["From"] = user

    if recipients is None:
        recipients = _parse_header_addresses(message.get("To", ""))
        recipients.extend(_parse_header_addresses(message.get("Cc", "")))

    if not recipients:
        raise ValueError("No hay destinatarios para enviar el correo.")

    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.ehlo()
        server.starttls()
        server.login(user, password)
        server.sendmail(user, recipients, message.as_string())


def _parse_header_addresses(header: str) -> list[str]:
    return [addr.strip() for addr in header.split(",") if addr.strip()]
