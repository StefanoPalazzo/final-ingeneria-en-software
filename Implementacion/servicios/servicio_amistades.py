import uuid
from base_de_datos import BaseDeDatos
from email_service import EmailService
from modelos.notificacion import NotificacionFactory


class ServicioAmistades:
    def __init__(self, db: BaseDeDatos, email_service: EmailService):
        self.db = db
        self.email_service = email_service
        self._tokens: dict[str, tuple[int, int]] = {}

    def enviarSolicitud(self, remitente_id: int, destinatario_id: int) -> bool:
        existe = self.db.consultar_uno(
            "SELECT id FROM solicitudes_amistad "
            "WHERE remitente_id=? AND destinatario_id=? AND estado='pendiente'",
            (remitente_id, destinatario_id),
        )
        if existe:
            return False
        self.db.ejecutar(
            "INSERT INTO solicitudes_amistad (remitente_id,destinatario_id) VALUES (?,?)",
            (remitente_id, destinatario_id),
        )
        destino = self.db.consultar_uno(
            "SELECT email FROM usuarios WHERE id=?", (destinatario_id,)
        )
        remitente = self.db.consultar_uno(
            "SELECT usuario FROM usuarios WHERE id=?", (remitente_id,)
        )
        token = str(uuid.uuid4())
        self._tokens[token] = (remitente_id, destinatario_id)
        if destino and remitente:
            self.email_service.enviarSolicitudAmistad(
                destino["email"], remitente["usuario"], token
            )
        notif = NotificacionFactory.crearNotificacion(
            "solicitud_amistad", f"{remitente['usuario']} te envió una solicitud"
        )
        self.db.ejecutar(
            "INSERT INTO notificaciones (tipo,mensaje,usuario_id) VALUES (?,?,?)",
            (notif.tipo, notif.mensaje, destinatario_id),
        )
        return True

    def responderSolicitud(self, solicitud_id: int, aceptar: bool) -> bool:
        sol = self.db.consultar_uno(
            "SELECT * FROM solicitudes_amistad WHERE id=? AND estado='pendiente'",
            (solicitud_id,),
        )
        if not sol:
            return False
        estado = "aceptada" if aceptar else "rechazada"
        self.db.ejecutar(
            "UPDATE solicitudes_amistad SET estado=? WHERE id=?",
            (estado, solicitud_id),
        )
        if aceptar:
            u1, u2 = sol["remitente_id"], sol["destinatario_id"]
            self.db.ejecutar(
                "INSERT OR IGNORE INTO amistades VALUES (?,?)", (u1, u2)
            )
            self.db.ejecutar(
                "INSERT OR IGNORE INTO amistades VALUES (?,?)", (u2, u1)
            )
        return True

    def obtenerSolicitudesPendientes(self, usuario_id: int) -> list:
        return self.db.consultar(
            "SELECT sa.id, u.nombre, u.apellido, u.usuario, sa.fecha "
            "FROM solicitudes_amistad sa "
            "JOIN usuarios u ON u.id = sa.remitente_id "
            "WHERE sa.destinatario_id=? AND sa.estado='pendiente'",
            (usuario_id,),
        )

    def obtenerAmigos(self, usuario_id: int) -> list:
        return self.db.consultar(
            "SELECT u.id, u.nombre, u.apellido, u.usuario "
            "FROM amistades a JOIN usuarios u ON u.id = a.usuario2_id "
            "WHERE a.usuario1_id=?",
            (usuario_id,),
        )
