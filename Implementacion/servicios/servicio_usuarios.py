import hashlib
from datetime import date, datetime

from werkzeug.security import check_password_hash, generate_password_hash

from base_de_datos import BaseDeDatos
from modelos.muro import Muro
from modelos.perfil import Perfil
from modelos.usuario import Usuario


class ServicioUsuarios:
    def __init__(self, db: BaseDeDatos, email_service=None):
        self.db = db
        self.email_service = email_service

    def _hashear(self, contraseña: str) -> str:
        return generate_password_hash(contraseña, method="scrypt")

    def _es_hash_anterior(self, almacenada: str) -> bool:
        return len(almacenada) == 64 and all(c in "0123456789abcdef" for c in almacenada)

    def registrar(self, nombre: str, apellido: str, email: str,
                  usuario: str, contraseña: str, fecha_nacimiento=None) -> dict | None:
        email = email.strip().lower()
        usuario = usuario.strip().lower()
        if self.db.consultar_uno(
            "SELECT id FROM usuarios WHERE lower(email)=? OR lower(usuario)=?",
            (email, usuario),
        ):
            return None
        entidad = Usuario(nombre, apellido, email, usuario, contraseña)
        entidad.registrarse()
        uid = self.db.ejecutar(
            "INSERT INTO usuarios "
            "(nombre,apellido,email,usuario,contraseña,fecha_nacimiento) "
            "VALUES (?,?,?,?,?,?)",
            (entidad.nombre, entidad.apellido, email, usuario,
             self._hashear(entidad.contraseña), fecha_nacimiento),
        )
        self.db.ejecutar("INSERT INTO muros (usuario_id) VALUES (?)", (uid,))
        return self.obtenerPorId(uid)

    def iniciarSesion(self, usuario: str, contraseña: str) -> dict | None:
        registro = self.db.consultar_uno(
            "SELECT * FROM usuarios WHERE lower(usuario)=?", (usuario.lower(),)
        )
        if not registro:
            return None
        if not registro["activo"]:
            hasta = registro.get("deshabilitado_hasta")
            if hasta and datetime.fromisoformat(hasta) <= datetime.now():
                self.db.ejecutar(
                    "UPDATE usuarios SET activo=1, deshabilitado_hasta=NULL WHERE id=?",
                    (registro["id"],),
                )
                registro["activo"] = 1
            else:
                return None
        almacenada = registro["contraseña"]
        valida = (
            hashlib.sha256(contraseña.encode()).hexdigest() == almacenada
            if self._es_hash_anterior(almacenada)
            else check_password_hash(almacenada, contraseña)
        )
        if not valida:
            return None
        if self._es_hash_anterior(almacenada):
            self.db.ejecutar(
                "UPDATE usuarios SET contraseña=? WHERE id=?",
                (self._hashear(contraseña), registro["id"]),
            )
        return self.obtenerPorId(registro["id"])

    def buscarPorNombre(self, nombre: str, excluir_id: int | None = None) -> list:
        patron = f"%{nombre.strip()}%"
        params = [patron, patron, patron]
        excluir = ""
        if excluir_id is not None:
            excluir = " AND u.id<>?"
            params.append(excluir_id)
        return self.db.consultar(
            "SELECT u.id,u.nombre,u.apellido,u.usuario,u.privacidad_perfil, "
            "CASE WHEN a.usuario2_id IS NULL THEN 0 ELSE 1 END AS es_amigo "
            "FROM usuarios u LEFT JOIN amistades a "
            "ON a.usuario2_id=u.id AND a.usuario1_id=? "
            "WHERE (u.nombre LIKE ? OR u.apellido LIKE ? OR u.usuario LIKE ?) "
            "AND u.activo=1" + excluir + " ORDER BY u.nombre,u.apellido LIMIT 30",
            tuple([excluir_id or -1] + params),
        )

    def obtenerPorId(self, uid: int) -> dict | None:
        return self.db.consultar_uno(
            "SELECT id,nombre,apellido,email,usuario,activo,fecha_nacimiento,"
            "dias_recordatorio_cumple,descripcion,privacidad_perfil,creado_en,es_admin "
            "FROM usuarios WHERE id=?", (uid,),
        )

    def actualizarPerfil(self, uid: int, **kwargs) -> bool:
        permitidos = {
            "nombre", "apellido", "email", "fecha_nacimiento",
            "descripcion", "privacidad_perfil",
        }
        campos = {k: v for k, v in kwargs.items() if k in permitidos}
        if not campos:
            return False
        if "email" in campos:
            campos["email"] = campos["email"].strip().lower()
            duplicado = self.db.consultar_uno(
                "SELECT id FROM usuarios WHERE lower(email)=? AND id<>?",
                (campos["email"], uid),
            )
            if duplicado:
                return False
        sets = ", ".join(f"{campo}=?" for campo in campos)
        self.db.ejecutar(
            f"UPDATE usuarios SET {sets} WHERE id=?", (*campos.values(), uid)
        )
        self._notificarActualizacionPerfil(uid)
        return True

    def configurarCumple(self, uid: int, fecha_nacimiento: str, dias: int) -> bool:
        if dias < 0 or dias > 30:
            return False
        perfil = Perfil(Muro(uid))
        perfil.configurarCumple(dias)
        self.db.ejecutar(
            "UPDATE usuarios SET fecha_nacimiento=?, dias_recordatorio_cumple=? WHERE id=?",
            (fecha_nacimiento or None, perfil.diasRecordatorioCumple, uid),
        )
        return True

    def deshabilitar(self, uid: int, horas: int = 6):
        self.db.ejecutar(
            "UPDATE usuarios SET activo=0, "
            "deshabilitado_hasta=datetime('now', ?) WHERE id=?",
            (f"+{horas} hours", uid),
        )

    def reactivar(self, uid: int):
        self.db.ejecutar(
            "UPDATE usuarios SET activo=1, deshabilitado_hasta=NULL WHERE id=?", (uid,)
        )

    def listarUsuarios(self) -> list:
        return self.db.consultar(
            "SELECT id,nombre,apellido,email,usuario,activo,deshabilitado_hasta "
            "FROM usuarios ORDER BY nombre,apellido"
        )

    def publicarEnMuro(self, autor_id: int, propietario_id: int, contenido: str) -> dict | None:
        if not contenido or len(contenido) > 1000:
            return None
        if not self.puedeComentarMuro(autor_id, propietario_id):
            return None
        muro = self.db.consultar_uno("SELECT id FROM muros WHERE usuario_id=?", (propietario_id,))
        if not muro:
            return None
        entidad = Muro(propietario_id)
        entidad.actualizar("comentario", contenido)
        publicacion_id = self.db.ejecutar(
            "INSERT INTO publicaciones_muro(contenido,muro_id,autor_id) VALUES (?,?,?)",
            (contenido, muro["id"], autor_id),
        )
        if autor_id != propietario_id:
            autor = self.obtenerPorId(autor_id)
            self.db.ejecutar(
                "INSERT INTO notificaciones(tipo,mensaje,usuario_id) VALUES ('muro',?,?)",
                (f"{autor['usuario']} dejó un comentario en tu muro", propietario_id),
            )
        return self.db.consultar_uno(
            "SELECT * FROM publicaciones_muro WHERE id=?", (publicacion_id,)
        )

    def puedeComentarMuro(self, autor_id: int, propietario_id: int) -> bool:
        if autor_id == propietario_id:
            return True
        if not self.db.consultar_uno(
            "SELECT 1 FROM amistades WHERE usuario1_id=? AND usuario2_id=?",
            (propietario_id, autor_id),
        ):
            return False
        muro = self.db.consultar_uno(
            "SELECT id,permiso FROM muros WHERE usuario_id=?", (propietario_id,)
        )
        if not muro:
            return False
        if muro["permiso"] == "publico":
            return True
        if muro["permiso"] == "privado":
            return False
        return bool(self.db.consultar_uno(
            "SELECT 1 FROM muro_grupos_comentario mg "
            "JOIN grupo_miembros gm ON gm.grupo_id=mg.grupo_id "
            "JOIN grupos g ON g.id=mg.grupo_id "
            "WHERE mg.muro_id=? AND gm.usuario_id=? AND g.propietario_id=?",
            (muro["id"], autor_id, propietario_id),
        ))

    def definirPermisosMuro(self, propietario_id: int, permiso: str,
                            grupo_ids: list[int]) -> bool:
        if permiso not in {"publico", "privado", "grupos"}:
            return False
        muro = self.db.consultar_uno("SELECT id FROM muros WHERE usuario_id=?", (propietario_id,))
        if not muro:
            return False
        self.db.ejecutar("UPDATE muros SET permiso=? WHERE id=?", (permiso, muro["id"]))
        self.db.ejecutar("DELETE FROM muro_grupos_comentario WHERE muro_id=?", (muro["id"],))
        for grupo_id in set(grupo_ids):
            if self.db.consultar_uno(
                "SELECT 1 FROM grupos WHERE id=? AND propietario_id=?",
                (grupo_id, propietario_id),
            ):
                self.db.ejecutar(
                    "INSERT INTO muro_grupos_comentario(muro_id,grupo_id) VALUES (?,?)",
                    (muro["id"], grupo_id),
                )
        return True

    def obtenerMuro(self, propietario_id: int, visitante_id: int) -> dict | None:
        propietario = self.obtenerPorId(propietario_id)
        if not propietario or not propietario["activo"]:
            return None
        if propietario["privacidad_perfil"] == "privado" and visitante_id != propietario_id:
            if not self.db.consultar_uno(
                "SELECT 1 FROM amistades WHERE usuario1_id=? AND usuario2_id=?",
                (propietario_id, visitante_id),
            ):
                return None
        muro = self.db.consultar_uno("SELECT * FROM muros WHERE usuario_id=?", (propietario_id,))
        muro["publicaciones"] = self._consultarPublicaciones(
            "WHERE pm.muro_id=?", (muro["id"],)
        )
        muro["puede_comentar"] = self.puedeComentarMuro(visitante_id, propietario_id)
        muro["grupos_seleccionados"] = [
            fila["grupo_id"] for fila in self.db.consultar(
                "SELECT grupo_id FROM muro_grupos_comentario WHERE muro_id=?", (muro["id"],)
            )
        ]
        return muro

    def obtenerFeed(self, usuario_id: int) -> list:
        return self._consultarPublicaciones(
            "WHERE m.usuario_id IN (SELECT usuario2_id FROM amistades "
            "WHERE usuario1_id=? UNION SELECT ?)",
            (usuario_id, usuario_id),
        )

    def modificarPublicacion(self, publicacion_id: int, autor_id: int, contenido: str) -> bool:
        if not contenido or len(contenido) > 1000:
            return False
        if not self.db.consultar_uno(
            "SELECT 1 FROM publicaciones_muro WHERE id=? AND autor_id=? AND eliminado=0",
            (publicacion_id, autor_id),
        ):
            return False
        self.db.ejecutar(
            "UPDATE publicaciones_muro SET contenido=? WHERE id=?", (contenido, publicacion_id)
        )
        return True

    def eliminarPublicacion(self, publicacion_id: int, usuario_id: int,
                            motivo: str = "Comentario eliminado por el usuario") -> bool:
        publicacion = self.db.consultar_uno(
            "SELECT pm.autor_id,m.usuario_id AS propietario_id FROM publicaciones_muro pm "
            "JOIN muros m ON m.id=pm.muro_id WHERE pm.id=?", (publicacion_id,)
        )
        if not publicacion or usuario_id not in {
            publicacion["autor_id"], publicacion["propietario_id"]
        }:
            return False
        self.db.ejecutar(
            "UPDATE publicaciones_muro SET eliminado=1,motivo_eliminacion=? WHERE id=?",
            (motivo, publicacion_id),
        )
        return True

    def obtenerSugerencias(self, usuario_id: int) -> list:
        return self.db.consultar(
            "SELECT u.id,u.nombre,u.apellido,u.usuario,COUNT(*) AS amigos_en_comun "
            "FROM usuarios u "
            "JOIN amistades candidato ON candidato.usuario1_id=u.id "
            "JOIN amistades propios ON propios.usuario1_id=? "
            "AND propios.usuario2_id=candidato.usuario2_id "
            "LEFT JOIN amistades existente ON existente.usuario1_id=? "
            "AND existente.usuario2_id=u.id "
            "WHERE u.id<>? AND u.activo=1 AND existente.usuario2_id IS NULL "
            "GROUP BY u.id HAVING COUNT(*)>2 ORDER BY amigos_en_comun DESC,u.nombre LIMIT 8",
            (usuario_id, usuario_id, usuario_id),
        )

    def obtenerCumpleanosProximos(self, usuario_id: int, dias: int | None = None) -> list:
        if dias is None:
            configuracion = self.db.consultar_uno(
                "SELECT dias_recordatorio_cumple FROM usuarios WHERE id=?", (usuario_id,)
            )
            dias = configuracion["dias_recordatorio_cumple"] if configuracion else 0
        amigos = self.db.consultar(
            "SELECT u.id,u.nombre,u.apellido,u.fecha_nacimiento FROM amistades a "
            "JOIN usuarios u ON u.id=a.usuario2_id WHERE a.usuario1_id=? "
            "AND u.activo=1 AND u.fecha_nacimiento IS NOT NULL", (usuario_id,),
        )
        proximos = []
        for amigo in amigos:
            faltan = self._diasHastaCumple(amigo["fecha_nacimiento"])
            if faltan <= dias:
                amigo["dias"] = faltan
                proximos.append(amigo)
        return sorted(proximos, key=lambda item: (item["dias"], item["nombre"]))

    def avisarCumpleaños(self) -> int:
        enviados = 0
        hoy = date.today().isoformat()
        usuarios = self.db.consultar(
            "SELECT id,email,dias_recordatorio_cumple FROM usuarios WHERE activo=1"
        )
        for usuario in usuarios:
            proximos_sitio = self.obtenerCumpleanosProximos(
                usuario["id"], usuario["dias_recordatorio_cumple"]
            )
            for cumple in proximos_sitio:
                mensaje = self._mensajeCumple(cumple)
                if not self.db.consultar_uno(
                    "SELECT id FROM notificaciones WHERE usuario_id=? AND tipo='cumpleanos' "
                    "AND mensaje=? AND date(fecha)=date('now')",
                    (usuario["id"], mensaje),
                ):
                    self.db.ejecutar(
                        "INSERT INTO notificaciones(tipo,mensaje,usuario_id) "
                        "VALUES ('cumpleanos',?,?)", (mensaje, usuario["id"]),
                    )
            proximos_email = self.obtenerCumpleanosProximos(usuario["id"], 7)
            ya_enviado = self.db.consultar_uno(
                "SELECT 1 FROM emails_cumpleanos WHERE usuario_id=? AND fecha=?",
                (usuario["id"], hoy),
            )
            if proximos_email and not ya_enviado:
                detalle = "\n".join(f"- {self._mensajeCumple(c)}" for c in proximos_email)
                if self.email_service and self.email_service.enviarNotificacion(
                    usuario["email"], f"Cumpleaños de tus amigos en los próximos 7 días:\n{detalle}"
                ):
                    self.db.ejecutar(
                        "INSERT INTO emails_cumpleanos(usuario_id,fecha) VALUES (?,?)",
                        (usuario["id"], hoy),
                    )
                    enviados += 1
        return enviados

    def _consultarPublicaciones(self, condicion: str, params: tuple) -> list:
        return self.db.consultar(
            "SELECT pm.id,pm.contenido,pm.fecha,pm.eliminado,pm.motivo_eliminacion,"
            "u.id AS autor_id,u.nombre,u.apellido,u.usuario,m.usuario_id AS muro_usuario_id "
            "FROM publicaciones_muro pm JOIN muros m ON m.id=pm.muro_id "
            "JOIN usuarios u ON u.id=pm.autor_id " + condicion +
            " ORDER BY pm.fecha DESC,pm.id DESC LIMIT 50", params,
        )

    def _notificarActualizacionPerfil(self, usuario_id: int):
        usuario = self.obtenerPorId(usuario_id)
        amigos = self.db.consultar(
            "SELECT usuario1_id FROM amistades WHERE usuario2_id=?", (usuario_id,)
        )
        for amigo in amigos:
            mensaje = f"{usuario['usuario']} actualizó su perfil"
            if not self.db.consultar_uno(
                "SELECT id FROM notificaciones WHERE usuario_id=? AND tipo='perfil' "
                "AND mensaje=? AND datetime(fecha)>=datetime('now','-10 minutes')",
                (amigo["usuario1_id"], mensaje),
            ):
                self.db.ejecutar(
                    "INSERT INTO notificaciones(tipo,mensaje,usuario_id) VALUES ('perfil',?,?)",
                    (mensaje, amigo["usuario1_id"]),
                )

    def _diasHastaCumple(self, fecha_nacimiento: str) -> int:
        nacimiento = date.fromisoformat(fecha_nacimiento)
        hoy = date.today()
        try:
            proximo = nacimiento.replace(year=hoy.year)
        except ValueError:
            proximo = date(hoy.year, 2, 28)
        if proximo < hoy:
            try:
                proximo = nacimiento.replace(year=hoy.year + 1)
            except ValueError:
                proximo = date(hoy.year + 1, 2, 28)
        return (proximo - hoy).days

    def _mensajeCumple(self, cumple: dict) -> str:
        if cumple["dias"] == 0:
            return f"Hoy cumple años {cumple['nombre']} {cumple['apellido']}"
        return f"{cumple['nombre']} {cumple['apellido']} cumple años en {cumple['dias']} día(s)"
