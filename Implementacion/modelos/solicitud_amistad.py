from datetime import datetime


class SolicitudAmistad:
    def __init__(self, remitente_id: int, destinatario_id: int):
        self.fecha = datetime.now()
        self.estado = "pendiente"
        self.remitente_id = remitente_id
        self.destinatario_id = destinatario_id

    def enviar(self):
        self.estado = "pendiente"

    def aceptar(self):
        self.estado = "aceptada"

    def rechazar(self):
        self.estado = "rechazada"
