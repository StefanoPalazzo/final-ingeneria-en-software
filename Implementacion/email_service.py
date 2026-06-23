import os
import smtplib
from email.message import EmailMessage


class EmailService:
    def __init__(self):
        self.host = os.environ.get("UMBOOK_SMTP_HOST")
        self.port = int(os.environ.get("UMBOOK_SMTP_PORT", "587"))
        self.usuario = os.environ.get("UMBOOK_SMTP_USER")
        self.contraseña = os.environ.get("UMBOOK_SMTP_PASSWORD")
        self.remitente = os.environ.get("UMBOOK_SMTP_FROM", self.usuario or "noreply@umbook.local")
        self.base_url = os.environ.get("UMBOOK_BASE_URL", "http://localhost:5000")

    def _enviar(self, destino: str, asunto: str, contenido: str) -> bool:
        if not self.host:
            print(f"[EMAIL SIMULADO] Para: {destino} | {asunto} | {contenido}")
            return True
        mensaje = EmailMessage()
        mensaje["From"] = self.remitente
        mensaje["To"] = destino
        mensaje["Subject"] = asunto
        mensaje.set_content(contenido)
        try:
            with smtplib.SMTP(self.host, self.port, timeout=10) as servidor:
                servidor.starttls()
                if self.usuario and self.contraseña:
                    servidor.login(self.usuario, self.contraseña)
                servidor.send_message(mensaje)
            return True
        except (OSError, smtplib.SMTPException) as error:
            print(f"[EMAIL ERROR] {error}")
            return False

    def enviarSolicitudAmistad(self, email_destino: str, remitente: str, token: str):
        link = f"{self.base_url.rstrip('/')}/amistad/responder/{token}"
        return self._enviar(
            email_destino,
            f"{remitente} te envió una solicitud de amistad",
            f"Abrí este enlace para aceptar o rechazar la solicitud:\n{link}",
        )

    def enviarNotificacion(self, email_destino: str, mensaje: str):
        return self._enviar(email_destino, "Nueva notificación en UMBook", mensaje)
