import uuid

from base_de_datos import BaseDeDatos
from email_service import EmailService
from modelos.notificacion import NotificacionFactory
from modelos.solicitud_amistad import SolicitudAmistad


class ServicioAmistades:
    def __init__(self, db: BaseDeDatos, email_service: EmailService):
        self.db = db
        self.email_service = email_service

    def enviarSolicitud(self, remitente_id: int, destinatario_id: int) -> bool:
        if remitente_id == destinatario_id:
            return False
        usuarios = self.db.consultar(
            "SELECT id,email,usuario,activo FROM usuarios WHERE id IN (?,?)",
            (remitente_id, destinatario_id),
        )
        if len(usuarios) != 2 or not all(u["activo"] for u in usuarios):
            return False
        if self.db.consultar_uno(
            "SELECT 1 FROM amistades WHERE usuario1_id=? AND usuario2_id=?",
            (remitente_id, destinatario_id),
        ):
            return False
        existe = self.db.consultar_uno(
            "SELECT id FROM solicitudes_amistad WHERE estado='pendiente' AND "
            "((remitente_id=? AND destinatario_id=?) OR "
            "(remitente_id=? AND destinatario_id=?))",
            (remitente_id, destinatario_id, destinatario_id, remitente_id),
        )
        if existe:
            return False
        token = str(uuid.uuid4())
        entidad = SolicitudAmistad(remitente_id, destinatario_id)
        entidad.enviar()
        solicitud_id = self.db.ejecutar(
            "INSERT INTO solicitudes_amistad "
            "(remitente_id,destinatario_id,token) VALUES (?,?,?)",
            (remitente_id, destinatario_id, token),
        )
        destino = next(u for u in usuarios if u["id"] == destinatario_id)
        remitente = next(u for u in usuarios if u["id"] == remitente_id)
        self.email_service.enviarSolicitudAmistad(
            destino["email"], remitente["usuario"], token
        )
        notif = NotificacionFactory.crearNotificacion(
            "solicitud_amistad", f"{remitente['usuario']} te envió una solicitud de amistad"
        )
        self.db.ejecutar(
            "INSERT INTO notificaciones (tipo,mensaje,usuario_id) VALUES (?,?,?)",
            (notif.tipo, notif.mensaje, destinatario_id),
        )
        return solicitud_id > 0

    def responderSolicitud(self, solicitud_id: int, aceptar: bool,
                            usuario_id: int | None = None) -> bool:
        sql = "SELECT * FROM solicitudes_amistad WHERE id=? AND estado='pendiente'"
        params = [solicitud_id]
        if usuario_id is not None:
            sql += " AND destinatario_id=?"
            params.append(usuario_id)
        sol = self.db.consultar_uno(sql, tuple(params))
        if not sol:
            return False
        estado = "aceptada" if aceptar else "rechazada"
        entidad = SolicitudAmistad(sol["remitente_id"], sol["destinatario_id"])
        entidad.aceptar() if aceptar else entidad.rechazar()
        estado = entidad.estado
        self.db.ejecutar(
            "UPDATE solicitudes_amistad SET estado=?, token=NULL WHERE id=?",
            (estado, solicitud_id),
        )
        if aceptar:
            u1, u2 = sol["remitente_id"], sol["destinatario_id"]
            self.db.ejecutar("INSERT OR IGNORE INTO amistades VALUES (?,?)", (u1, u2))
            self.db.ejecutar("INSERT OR IGNORE INTO amistades VALUES (?,?)", (u2, u1))
            self.db.ejecutar(
                "INSERT INTO notificaciones(tipo,mensaje,usuario_id) "
                "SELECT 'amistad_aceptada', usuario || ' aceptó tu solicitud', ? "
                "FROM usuarios WHERE id=?", (u1, u2),
            )
        return True

    def responderSolicitudPorToken(self, token: str, aceptar: bool) -> bool:
        sol = self.db.consultar_uno(
            "SELECT id FROM solicitudes_amistad WHERE token=? AND estado='pendiente'", (token,)
        )
        return bool(sol and self.responderSolicitud(sol["id"], aceptar))

    def obtenerSolicitudesPendientes(self, usuario_id: int) -> list:
        return self.db.consultar(
            "SELECT sa.id,u.id AS usuario_id,u.nombre,u.apellido,u.usuario,sa.fecha "
            "FROM solicitudes_amistad sa JOIN usuarios u ON u.id=sa.remitente_id "
            "WHERE sa.destinatario_id=? AND sa.estado='pendiente' ORDER BY sa.fecha DESC",
            (usuario_id,),
        )

    def obtenerAmigos(self, usuario_id: int) -> list:
        return self.db.consultar(
            "SELECT u.id,u.nombre,u.apellido,u.usuario,u.descripcion "
            "FROM amistades a JOIN usuarios u ON u.id=a.usuario2_id "
            "WHERE a.usuario1_id=? AND u.activo=1 ORDER BY u.nombre,u.apellido",
            (usuario_id,),
        )

    def eliminarAmistad(self, usuario_id: int, amigo_id: int) -> bool:
        if not self.db.consultar_uno(
            "SELECT 1 FROM amistades WHERE usuario1_id=? AND usuario2_id=?",
            (usuario_id, amigo_id),
        ):
            return False
        self.db.ejecutar(
            "DELETE FROM amistades WHERE "
            "(usuario1_id=? AND usuario2_id=?) OR (usuario1_id=? AND usuario2_id=?)",
            (usuario_id, amigo_id, amigo_id, usuario_id),
        )
        self.db.ejecutar(
            "DELETE FROM grupo_miembros WHERE usuario_id=? AND grupo_id IN "
            "(SELECT id FROM grupos WHERE propietario_id=?)", (amigo_id, usuario_id),
        )
        self.db.ejecutar(
            "DELETE FROM grupo_miembros WHERE usuario_id=? AND grupo_id IN "
            "(SELECT id FROM grupos WHERE propietario_id=?)", (usuario_id, amigo_id),
        )
        return True
