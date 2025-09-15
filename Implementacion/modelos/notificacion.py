from datetime import datetime


class Notificacion:
    def __init__(self, tipo: str, mensaje: str):
        self.tipo = tipo
        self.mensaje = mensaje
        self.fecha = datetime.now()


class NotificacionFactory:
    @staticmethod
    def crearNotificacion(tipo: str, mensaje: str) -> Notificacion:
        return Notificacion(tipo, mensaje)
