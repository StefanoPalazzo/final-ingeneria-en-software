from base_de_datos import BaseDeDatos


class ServicioAlbum:
    def __init__(self, db: BaseDeDatos):
        self.db = db

    def crearAlbum(self, nombre: str, usuario_id: int,
                   permiso_visual: str = "publico",
                   permiso_comentario: str = "publico") -> dict:
        aid = self.db.ejecutar(
            "INSERT INTO albumes (nombre,usuario_id,permiso_visual,permiso_comentario) "
            "VALUES (?,?,?,?)",
            (nombre, usuario_id, permiso_visual, permiso_comentario),
        )
        return self.db.consultar_uno("SELECT * FROM albumes WHERE id=?", (aid,))

    def agregarFoto(self, album_id: int, url: str) -> dict:
        fid = self.db.ejecutar(
            "INSERT INTO fotos (url,album_id) VALUES (?,?)", (url, album_id)
        )
        return self.db.consultar_uno("SELECT * FROM fotos WHERE id=?", (fid,))

    def definirPermisos(self, album_id: int, permiso_visual: str,
                        permiso_comentario: str):
        self.db.ejecutar(
            "UPDATE albumes SET permiso_visual=?, permiso_comentario=? WHERE id=?",
            (permiso_visual, permiso_comentario, album_id),
        )

    def agregarComentario(self, foto_id: int, contenido: str,
                          usuario_id: int) -> dict:
        cid = self.db.ejecutar(
            "INSERT INTO comentarios (contenido,foto_id,usuario_id) VALUES (?,?,?)",
            (contenido, foto_id, usuario_id),
        )
        return self.db.consultar_uno(
            "SELECT * FROM comentarios WHERE id=?", (cid,)
        )

    def obtenerAlbumesDeUsuario(self, usuario_id: int) -> list:
        return self.db.consultar(
            "SELECT * FROM albumes WHERE usuario_id=?", (usuario_id,)
        )

    def obtenerFotosDeAlbum(self, album_id: int) -> list:
        return self.db.consultar(
            "SELECT * FROM fotos WHERE album_id=?", (album_id,)
        )
