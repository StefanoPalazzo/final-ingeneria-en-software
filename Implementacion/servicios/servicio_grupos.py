from base_de_datos import BaseDeDatos


class ServicioGrupos:
    def __init__(self, db: BaseDeDatos):
        self.db = db

    def crearGrupo(self, nombre: str, propietario_id: int) -> dict:
        gid = self.db.ejecutar(
            "INSERT INTO grupos (nombre,propietario_id) VALUES (?,?)",
            (nombre, propietario_id),
        )
        self.db.ejecutar(
            "INSERT INTO grupo_miembros VALUES (?,?)", (gid, propietario_id)
        )
        return self.db.consultar_uno("SELECT * FROM grupos WHERE id=?", (gid,))

    def agregarAmigo(self, grupo_id: int, usuario_id: int) -> bool:
        existe = self.db.consultar_uno(
            "SELECT 1 FROM grupo_miembros WHERE grupo_id=? AND usuario_id=?",
            (grupo_id, usuario_id),
        )
        if existe:
            return False
        self.db.ejecutar(
            "INSERT INTO grupo_miembros VALUES (?,?)", (grupo_id, usuario_id)
        )
        return True

    def asignarPermisos(self, grupo_id: int, permiso_visual: str,
                        permiso_comentario: str):
        self.db.ejecutar(
            "UPDATE grupos SET permiso_visual=?, permiso_comentario=? WHERE id=?",
            (permiso_visual, permiso_comentario, grupo_id),
        )

    def obtenerGruposDeUsuario(self, usuario_id: int) -> list:
        return self.db.consultar(
            "SELECT g.* FROM grupos g "
            "JOIN grupo_miembros gm ON gm.grupo_id = g.id "
            "WHERE gm.usuario_id=?",
            (usuario_id,),
        )

    def obtenerMiembros(self, grupo_id: int) -> list:
        return self.db.consultar(
            "SELECT u.id, u.nombre, u.apellido, u.usuario "
            "FROM grupo_miembros gm JOIN usuarios u ON u.id = gm.usuario_id "
            "WHERE gm.grupo_id=?",
            (grupo_id,),
        )
