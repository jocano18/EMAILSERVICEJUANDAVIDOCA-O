"""Ejemplo de uso real del paquete send_email. Ver README.md para instrucciones."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from send_email.decorator import send_email

TEMPLATE_PATH = Path(__file__).parent / "templates" / "notification.html"
MAIL_TO = os.environ.get("MAIL_TO", "destinatario@ejemplo.com")
MAIL_BCC = os.environ.get("MAIL_BCC") or None
ATTACHMENT_PATH = os.environ.get("ATTACHMENT_PATH") or None


def load_notification_html(message: str) -> str:
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    return template.replace("{{ message }}", message)


@send_email(
    to=MAIL_TO,
    subject="Prueba del servicio de correo",
    body_key="body",
    html=True,
    bcc=MAIL_BCC,
    attachments=ATTACHMENT_PATH,
    on_error="raise",
)
def send_notification():
    html_body = load_notification_html(
        "Hola, este es un mensaje de prueba enviado desde el entorno local Juan David Ocaño Huertas FELIZ TARDE ESTIMADO DOCENTE, ajunto link del repositorio ."
    )
    return {"body": html_body, "status": "ok"}


if __name__ == "__main__":
    print(f"Enviando correo HTML a {MAIL_TO} ...")
    if MAIL_BCC:
        print(f"  Con copia oculta (BCC): {MAIL_BCC}")
    if ATTACHMENT_PATH:
        print(f"  Con adjunto: {ATTACHMENT_PATH}")
    result = send_notification()
    print("Correo enviado. Retorno de la función:", result)
