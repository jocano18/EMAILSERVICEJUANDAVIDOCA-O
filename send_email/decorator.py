import functools

from . import builder, smtp


def _extract_body(result, body_key):
    # Prioridad: dict[body_key] → str directo → str(result)
    if isinstance(result, dict) and body_key is not None:
        return result[body_key]
    if isinstance(result, str):
        return result
    return str(result)


def _as_list(value):
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    return list(value)


def _merge_attachments(static, result, attachments_key):
    paths = _as_list(static)
    if isinstance(result, dict) and attachments_key is not None:
        paths.extend(_as_list(result.get(attachments_key)))
    return paths or None


def _handle_send_error(exc: Exception, on_error: str) -> None:
    if on_error == "raise":
        raise exc
    if on_error == "log":
        print(f"[send_email] Error al enviar correo: {exc}")


def send_email(
    to,
    subject,
    body_key=None,
    html=False,
    cc=None,
    bcc=None,
    attachments=None,
    attachments_key=None,
    on_error="raise",
):
    """Decorador parametrizado: ejecuta la función, envía correo y devuelve su resultado."""

    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            body = _extract_body(result, body_key)
            file_paths = _merge_attachments(attachments, result, attachments_key)

            try:
                message, recipients = builder.build_message(
                    to,
                    subject,
                    body,
                    html=html,
                    cc=cc,
                    bcc=bcc,
                    attachments=file_paths,
                )
                smtp.dispatch(message, recipients)
            except Exception as exc:
                _handle_send_error(exc, on_error)

            return result

        return wrapper

    return decorator
