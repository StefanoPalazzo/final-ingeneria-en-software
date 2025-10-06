class EmailService:
    def enviarSolicitudAmistad(self, email_destino: str, remitente: str, token: str):
        link = f"http://localhost:5000/amistad/responder/{token}"
        print(f"[EMAIL] Para: {email_destino}")
        print(f"[EMAIL] {remitente} te envió una solicitud de amistad.")
        print(f"[EMAIL] Aceptar/Rechazar: {link}")

    def enviarNotificacion(self, email_destino: str, mensaje: str):
        print(f"[EMAIL] Para: {email_destino} — {mensaje}")
