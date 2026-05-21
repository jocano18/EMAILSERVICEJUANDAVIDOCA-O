import mimetypes
from email import encoders
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path


def _normalize_addresses(addresses) -> list[str]:
    if addresses is None:
        return []
    if isinstance(addresses, str):
        return [addr.strip() for addr in addresses.split(",") if addr.strip()]
    return [str(addr).strip() for addr in addresses if str(addr).strip()]


def _normalize_attachments(attachments) -> list[str]:
    if attachments is None:
        return []
    if isinstance(attachments, str):
        return [attachments]
    return [str(path) for path in attachments]


def _format_header(addresses) -> str:
    return ", ".join(_normalize_addresses(addresses))


def _collect_recipients(to, cc=None, bcc=None) -> list[str]:
    seen: set[str] = set()
    recipients: list[str] = []
    for addr in (
        _normalize_addresses(to)
        + _normalize_addresses(cc)
        + _normalize_addresses(bcc)
    ):
        if addr not in seen:
            seen.add(addr)
            recipients.append(addr)
    return recipients


def _attach_file(message: MIMEMultipart, filepath: str | Path) -> None:
    path = Path(filepath)
    if not path.is_file():
        raise FileNotFoundError(f"No se encontró el adjunto: {path}")

    mime_type, _ = mimetypes.guess_type(path.name)
    if mime_type:
        maintype, subtype = mime_type.split("/", 1)
    else:
        maintype, subtype = "application", "octet-stream"

    part = MIMEBase(maintype, subtype)
    part.set_payload(path.read_bytes())
    encoders.encode_base64(part)
    part.add_header("Content-Disposition", "attachment", filename=path.name)
    message.attach(part)


def build_message(
    to: str | list[str],
    subject: str,
    body: str,
    html: bool = False,
    cc: str | list[str] | None = None,
    bcc: str | list[str] | None = None,
    attachments: str | list[str] | None = None,
) -> tuple[MIMEMultipart, list[str]]:
    """Ensambla un mensaje MIME con cuerpo, destinatarios visibles y adjuntos."""
    subtype = "html" if html else "plain"
    message = MIMEMultipart()
    message["To"] = _format_header(to)
    message["Subject"] = subject

    cc_addrs = _normalize_addresses(cc)
    if cc_addrs:
        message["Cc"] = ", ".join(cc_addrs)

    message.attach(MIMEText(body, subtype, "utf-8"))

    for filepath in _normalize_attachments(attachments):
        _attach_file(message, filepath)

    recipients = _collect_recipients(to, cc, bcc)
    return message, recipients
