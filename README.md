# Mailer — envío de correos con Python

Paquete modular para enviar correos electrónicos vía Gmail SMTP. Diseñado para probarse en local sin Docker ni despliegues complejos.

## Estructura

```
mailer/
├── send_email/
│   ├── __init__.py
│   ├── decorator.py   # Decorador @send_email
│   ├── smtp.py        # Transporte SMTP (Gmail)
│   └── builder.py     # Ensamblado del mensaje MIME
├── templates/
│   └── notification.html
├── .env.example
├── example.py
├── requirements.txt
└── README.md
```

## Requisitos

- Python 3.10 o superior
- Cuenta Gmail con **verificación en 2 pasos** activada
- **Contraseña de aplicación** de Gmail ([crear aquí](https://myaccount.google.com/apppasswords))

## Configuración

### 1. Instalar dependencias

Desde la carpeta `mailer/`:

```powershell
py -m pip install -r requirements.txt
```

### 2. Variables de entorno

Copia el archivo de ejemplo y edítalo con tus credenciales:

```powershell
copy .env.example .env
```

Formato correcto del `.env`:

```env
GMAIL_USER=tu_correo@gmail.com
GMAIL_APP_PASSWORD=dbyytlxchgsnyokz
MAIL_TO=destino@gmail.com
MAIL_BCC=oculto@gmail.com
```

| Regla | Detalle |
|-------|---------|
| Sin espacios en `=` | Usa `MAIL_TO=correo@mail.com`, no `MAIL_TO= correo@mail.com` |
| Contraseña de aplicación | **Sin espacios**: Google la muestra como `abcd efgh ijkl mnop`, pero debes pegarla como `abcdefghijklmnop` |
| Comillas | Opcionales en correos; si usas comillas en la contraseña, no incluyas espacios dentro |

> Pon tus credenciales reales solo en `.env`, nunca en `.env.example` ni en el repositorio.

Contenido de `.env`:

| Variable | Obligatoria | Descripción |
|----------|-------------|-------------|
| `GMAIL_USER` | Sí | Correo Gmail emisor (ej. `tu_correo@gmail.com`) |
| `GMAIL_APP_PASSWORD` | Sí | Contraseña de aplicación de 16 caracteres |
| `MAIL_TO` | No | Destinatario del ejemplo; por defecto `destinatario@ejemplo.com` |
| `MAIL_BCC` | No | Copia oculta; varios correos separados por coma |
| `ATTACHMENT_PATH` | No | Ruta a un archivo adjunto para el ejemplo |

> **Importante:** no subas el archivo `.env` a repositorios. Solo `.env.example` debe versionarse.

### 3. Ejecutar el ejemplo

```powershell
py example.py
```

Si todo está bien configurado, verás un mensaje de confirmación y el correo llegará al destinatario indicado en `MAIL_TO`.

## Uso del decorador

El decorador `@send_email` ejecuta tu función, envía un correo con su valor de retorno y **devuelve ese mismo valor** sin modificarlo.

```python
from send_email.decorator import send_email

@send_email(
    to="cliente@ejemplo.com",
    subject="Confirmación de pedido",
    body_key="body",
    html=True,
    on_error="raise",
)
def procesar_pedido(pedido_id):
    cuerpo = f"<p>Tu pedido #{pedido_id} fue registrado.</p>"
    return {"body": cuerpo, "pedido_id": pedido_id}

resultado = procesar_pedido(42)
# El correo se envía automáticamente.
# resultado == {"body": "...", "pedido_id": 42}
```

### Resolución del cuerpo del correo

El decorador extrae el contenido del valor de retorno con esta prioridad:

1. `result[body_key]` — si el retorno es un `dict` y se pasó `body_key`
2. `result` directamente — si el retorno es un `str`
3. `str(result)` — en cualquier otro caso

### Parámetro `on_error`

Controla qué ocurre si **falla el envío** (no afecta la ejecución de la función decorada):

| Valor | Comportamiento |
|-------|----------------|
| `"raise"` | Propaga la excepción (por defecto) |
| `"log"` | Imprime el error y continúa |
| `"ignore"` | Silencia el error por completo |

### Ejemplo con texto plano

```python
@send_email(to="user@mail.com", subject="Aviso")
def avisar():
    return "Operación completada correctamente."
```

### Copia oculta (BCC) y copia (CC)

Los destinatarios en `bcc` reciben el correo pero **no aparecen** en las cabeceras visibles (`To` / `Cc`). Se incluyen solo en el sobre SMTP.

```python
@send_email(
    to="cliente@ejemplo.com",
    cc="supervisor@ejemplo.com",
    bcc=["auditoria@empresa.com", "archivo@empresa.com"],
    subject="Informe",
    body_key="body",
    html=True,
)
def enviar_informe():
    return {"body": "<p>Informe adjunto.</p>"}
```

`to`, `cc` y `bcc` aceptan un correo (`str`), una lista o varios correos en un string separados por coma.

### Adjuntos

Pásalos en el decorador, en el retorno de la función (con `attachments_key`) o en ambos:

```python
@send_email(
    to="cliente@ejemplo.com",
    subject="Documentos",
    body_key="body",
    attachments=["contrato.pdf"],
    attachments_key="attachments",
)
def generar_documentos():
    return {
        "body": "<p>Adjunto documentación.</p>",
        "attachments": ["anexo.xlsx"],
    }
```

Si un archivo no existe, el envío falla con `FileNotFoundError`.

## Plantillas HTML

El archivo `templates/notification.html` usa el placeholder `{{ message }}`. Sustitúyelo con `.replace()` de Python — sin Jinja2 ni motores de plantillas:

```python
from pathlib import Path

def load_notification_html(message: str) -> str:
    template = Path("templates/notification.html").read_text(encoding="utf-8")
    return template.replace("{{ message }}", message)
```

## Uso sin `.env` (variables del sistema)

Si prefieres no usar archivo `.env`, define las variables en la sesión de terminal:

```powershell
$env:GMAIL_USER = "tu_correo@gmail.com"
$env:GMAIL_APP_PASSWORD = "xxxx xxxx xxxx xxxx"
$env:MAIL_TO = "destino@ejemplo.com"
py example.py
```

El paquete `send_email` lee siempre desde `os.environ`; `python-dotenv` solo se usa en `example.py` para cargar el archivo `.env` local.

## Solución de problemas

| Error | Causa probable |
|-------|----------------|
| `Faltan variables de entorno requeridas` | `.env` no creado o variables vacías |
| `Authentication failed` | Contraseña incorrecta; usa contraseña de aplicación, no la de la cuenta |
| `SMTPAuthenticationError` | Verificación en 2 pasos no activada en Gmail |
| Correo no llega | Revisa carpeta de spam; confirma que `MAIL_TO` es correcto |
