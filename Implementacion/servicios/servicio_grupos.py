from base_de_datos import BaseDeDatos
from modelos.grupo import Grupo


class ServicioGrupos:
    MAXIMO_MIEMBROS = 255

    def __init__(self, db: BaseDeDatos):
        self.db = db

    def crearGrupo(self, nombre: str, propietario_id: int, descripcion: str = "",
                   permiso_visual: str = "privado",
                   permiso_comentario: str = "privado") -> dict:
        entidad = Grupo(nombre, propietario_id)
        gid = self.db.ejecutar(
            "INSERT INTO grupos "
            "(nombre,descripcion,propietario_id,permiso_visual,permiso_comentario) "
            "VALUES (?,?,?,?,?)",
            (entidad.nombre, descripcion, propietario_id, permiso_visual, permiso_comentario),
        )
        self.db.ejecutar("INSERT INTO grupo_miembros VALUES (?,?)", (gid, propietario_id))
        return self.db.consultar_uno("SELECT * FROM grupos WHERE id=?", (gid,))

    def agregarAmigo(self, grupo_id: int, usuario_id: int,
                     propietario_id: int | None = None) -> bool:
        grupo = self.db.consultar_uno("SELECT * FROM grupos WHERE id=?", (grupo_id,))
        if not grupo or (propietario_id is not None and grupo["propietario_id"] != propietario_id):
            return False
        cantidad = self.db.consultar_uno(
            "SELECT COUNT(*) AS total FROM grupo_miembros WHERE grupo_id=?", (grupo_id,)
        )["total"]
        if cantidad >= self.MAXIMO_MIEMBROS:
            return False
        if usuario_id != grupo["propietario_id"] and not self.db.consultar_uno(
            "SELECT 1 FROM amistades WHERE usuario1_id=? AND usuario2_id=?",
            (grupo["propietario_id"], usuario_id),
        ):
            return False
        if self.db.consultar_uno(
            "SELECT 1 FROM grupo_miembros WHERE grupo_id=? AND usuario_id=?",
            (grupo_id, usuario_id),
        ):
            return False
        entidad = Grupo(grupo["nombre"], grupo["propietario_id"])
        entidad.agregarAmigo(usuario_id)
        self.db.ejecutar("INSERT INTO grupo_miembros VALUES (?,?)", (grupo_id, usuario_id))
        return True

    def asignarPermisos(self, grupo_id: int, permiso_visual: str,
                        permiso_comentario: str,
                        propietario_id: int | None = None) -> bool:
        if propietario_id is not None and not self._esPropietario(grupo_id, propietario_id):
            return False
        self.db.ejecutar(
            "UPDATE grupos SET permiso_visual=?,permiso_comentario=? WHERE id=?",
            (permiso_visual, permiso_comentario, grupo_id),
        )
        return True

    def obtenerGruposDeUsuario(self, usuario_id: int) -> list:
        grupos = self.db.consultar(
            "SELECT g.*,COUNT(gm.usuario_id) AS cantidad_miembros "
            "FROM grupos g JOIN grupo_miembros acceso ON acceso.grupo_id=g.id "
            "LEFT JOIN grupo_miembros gm ON gm.grupo_id=g.id "
            "WHERE acceso.usuario_id=? GROUP BY g.id ORDER BY g.nombre", (usuario_id,)
        )
        for grupo in grupos:
            grupo["miembros"] = self.obtenerMiembros(grupo["id"])
        return grupos

    def obtenerGruposPropios(self, usuario_id: int) -> list:
        grupos = self.db.consultar(
            "SELECT g.*,COUNT(gm.usuario_id) AS cantidad_miembros FROM grupos g "
            "LEFT JOIN grupo_miembros gm ON gm.grupo_id=g.id "
            "WHERE g.propietario_id=? GROUP BY g.id ORDER BY g.nombre", (usuario_id,)
        )
        for grupo in grupos:
            grupo["miembros"] = self.obtenerMiembros(grupo["id"])
        return grupos

    def obtenerMiembros(self, grupo_id: int) -> list:
        return self.db.consultar(
            "SELECT u.id,u.nombre,u.apellido,u.usuario FROM grupo_miembros gm "
            "JOIN usuarios u ON u.id=gm.usuario_id WHERE gm.grupo_id=? "
            "ORDER BY u.nombre,u.apellido", (grupo_id,),
        )

    def actualizarGrupo(self, grupo_id: int, propietario_id: int, **datos) -> bool:
        if not self._esPropietario(grupo_id, propietario_id):
            return False
        permitidos = {"nombre", "descripcion", "permiso_visual", "permiso_comentario"}
        campos = {k: v for k, v in datos.items() if k in permitidos}
        if not campos:
            return False
        sets = ",".join(f"{campo}=?" for campo in campos)
        self.db.ejecutar(f"UPDATE grupos SET {sets} WHERE id=?", (*campos.values(), grupo_id))
        return True

    def eliminarAmigo(self, grupo_id: int, usuario_id: int, propietario_id: int) -> bool:
        if not self._esPropietario(grupo_id, propietario_id) or usuario_id == propietario_id:
            return False
        self.db.ejecutar(
            "DELETE FROM grupo_miembros WHERE grupo_id=? AND usuario_id=?", (grupo_id, usuario_id)
        )
        return True

    def eliminarGrupo(self, grupo_id: int, propietario_id: int) -> bool:
        if not self._esPropietario(grupo_id, propietario_id):
            return False
        self.db.ejecutar("DELETE FROM grupos WHERE id=?", (grupo_id,))
        return True

    def _esPropietario(self, grupo_id: int, propietario_id: int) -> bool:
        return bool(self.db.consultar_uno(
            "SELECT 1 FROM grupos WHERE id=? AND propietario_id=?", (grupo_id, propietario_id)
        ))
