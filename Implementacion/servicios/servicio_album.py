from base_de_datos import BaseDeDatos
from modelos.album import Album
from modelos.comentario import Comentario
from modelos.foto import Foto
from modelos.permiso import PermisoPrivado, PermisoPublico


class ServicioAlbum:
    PALABRAS_OFENSIVAS = {"idiota", "imbecil", "estupido", "estúpido"}

    def __init__(self, db: BaseDeDatos):
        self.db = db

    def crearAlbum(self, nombre: str, usuario_id: int,
                   permiso_visual: str = "publico",
                   permiso_comentario: str = "publico",
                   descripcion: str = "") -> dict:
        entidad = Album(nombre, usuario_id)
        entidad.definirPermisos(
            PermisoPublico() if permiso_visual == "publico" else PermisoPrivado(),
            PermisoPublico() if permiso_comentario == "publico" else PermisoPrivado(),
        )
        aid = self.db.ejecutar(
            "INSERT INTO albumes "
            "(nombre,descripcion,usuario_id,permiso_visual,permiso_comentario) "
            "VALUES (?,?,?,?,?)",
            (entidad.nombre, descripcion, usuario_id, permiso_visual, permiso_comentario),
        )
        return self.obtenerAlbum(aid, usuario_id)

    def agregarFoto(self, album_id: int, url: str, usuario_id: int | None = None,
                    titulo: str = "", descripcion: str = "") -> dict | None:
        if usuario_id is not None and not self._esPropietario(album_id, usuario_id):
            return None
        entidad = Foto(url)
        fid = self.db.ejecutar(
            "INSERT INTO fotos (url,titulo,descripcion,album_id) VALUES (?,?,?,?)",
            (entidad.url, titulo, descripcion, album_id),
        )
        return self.db.consultar_uno("SELECT * FROM fotos WHERE id=?", (fid,))

    def definirPermisos(self, album_id: int, permiso_visual: str,
                        permiso_comentario: str, usuario_id: int | None = None,
                        grupos_visual: list[int] | None = None,
                        grupos_comentario: list[int] | None = None) -> bool:
        if usuario_id is not None and not self._esPropietario(album_id, usuario_id):
            return False
        if permiso_visual not in {"publico", "privado", "grupos"} or \
                permiso_comentario not in {"publico", "privado", "grupos"}:
            return False
        self.db.ejecutar(
            "UPDATE albumes SET permiso_visual=?,permiso_comentario=? WHERE id=?",
            (permiso_visual, permiso_comentario, album_id),
        )
        self._guardarGruposPermiso(
            album_id, usuario_id, "album_grupos_visual", grupos_visual or []
        )
        self._guardarGruposPermiso(
            album_id, usuario_id, "album_grupos_comentario", grupos_comentario or []
        )
        return True

    def agregarComentario(self, foto_id: int, contenido: str,
                          usuario_id: int) -> dict | None:
        foto = self.db.consultar_uno(
            "SELECT f.id,a.usuario_id,a.permiso_comentario FROM fotos f "
            "JOIN albumes a ON a.id=f.album_id WHERE f.id=?", (foto_id,)
        )
        if not foto:
            return None
        if not self._tienePermiso(foto_id, usuario_id, "comentario", por_foto=True):
            return None
        normalizado = contenido.lower()
        if any(palabra in normalizado for palabra in self.PALABRAS_OFENSIVAS):
            return None
        entidad = Comentario(contenido, usuario_id)
        cid = self.db.ejecutar(
            "INSERT INTO comentarios (contenido,foto_id,usuario_id) VALUES (?,?,?)",
            (entidad.contenido, foto_id, usuario_id),
        )
        if foto["usuario_id"] != usuario_id:
            self.db.ejecutar(
                "INSERT INTO notificaciones(tipo,mensaje,usuario_id) "
                "SELECT 'comentario', usuario || ' comentó una foto de tu álbum', ? "
                "FROM usuarios WHERE id=?", (foto["usuario_id"], usuario_id),
            )
        return self.db.consultar_uno("SELECT * FROM comentarios WHERE id=?", (cid,))

    def obtenerAlbumesDeUsuario(self, usuario_id: int) -> list:
        albumes = self.db.consultar(
            "SELECT a.*,COUNT(f.id) AS cantidad_fotos,MIN(f.url) AS portada "
            "FROM albumes a LEFT JOIN fotos f ON f.album_id=a.id "
            "WHERE a.usuario_id=? GROUP BY a.id ORDER BY a.fecha_creacion DESC,a.id DESC",
            (usuario_id,),
        )
        return albumes

    def obtenerAlbumesVisibles(self, propietario_id: int, visitante_id: int) -> list:
        albumes = self.obtenerAlbumesDeUsuario(propietario_id)
        return [album for album in albumes if self._tienePermiso(
            album["id"], visitante_id, "visual"
        )]

    def obtenerAlbum(self, album_id: int, usuario_id: int | None = None) -> dict | None:
        album = self.db.consultar_uno(
            "SELECT a.*,u.nombre,u.apellido FROM albumes a "
            "JOIN usuarios u ON u.id=a.usuario_id WHERE a.id=?", (album_id,)
        )
        if not album:
            return None
        if usuario_id is None or not self._tienePermiso(album_id, usuario_id, "visual"):
            return None
        album["grupos_visual"] = [fila["grupo_id"] for fila in self.db.consultar(
            "SELECT grupo_id FROM album_grupos_visual WHERE album_id=?", (album_id,)
        )]
        album["grupos_comentario"] = [fila["grupo_id"] for fila in self.db.consultar(
            "SELECT grupo_id FROM album_grupos_comentario WHERE album_id=?", (album_id,)
        )]
        album["puede_comentar"] = self._tienePermiso(album_id, usuario_id, "comentario")
        album["fotos"] = self.obtenerFotosDeAlbum(album_id)
        return album

    def obtenerFotosDeAlbum(self, album_id: int) -> list:
        fotos = self.db.consultar(
            "SELECT * FROM fotos WHERE album_id=? ORDER BY fecha_subida DESC,id DESC", (album_id,)
        )
        for foto in fotos:
            foto["comentarios"] = self.db.consultar(
                "SELECT c.id,c.contenido,c.fecha,c.usuario_id,c.eliminado,"
                "c.motivo_eliminacion,u.nombre,u.apellido,u.usuario "
                "FROM comentarios c JOIN usuarios u ON u.id=c.usuario_id "
                "WHERE c.foto_id=? ORDER BY c.fecha,c.id",
                (foto["id"],),
            )
        return fotos

    def puedeVerFoto(self, nombre_archivo: str, usuario_id: int) -> bool:
        foto = self.db.consultar_uno(
            "SELECT id FROM fotos WHERE url=?", (f"/media/fotos/{nombre_archivo}",)
        )
        return bool(foto and self._tienePermiso(foto["id"], usuario_id, "visual", por_foto=True))

    def actualizarAlbum(self, album_id: int, usuario_id: int, **datos) -> bool:
        if not self._esPropietario(album_id, usuario_id):
            return False
        permitidos = {"nombre", "descripcion", "permiso_visual", "permiso_comentario"}
        campos = {k: v for k, v in datos.items() if k in permitidos}
        if not campos:
            return False
        sets = ",".join(f"{campo}=?" for campo in campos)
        self.db.ejecutar(f"UPDATE albumes SET {sets} WHERE id=?", (*campos.values(), album_id))
        return True

    def modificarComentario(self, comentario_id: int, usuario_id: int,
                            contenido: str) -> bool:
        if not contenido or len(contenido) > 300:
            return False
        if any(palabra in contenido.lower() for palabra in self.PALABRAS_OFENSIVAS):
            return False
        if not self.db.consultar_uno(
            "SELECT 1 FROM comentarios WHERE id=? AND usuario_id=? AND eliminado=0",
            (comentario_id, usuario_id),
        ):
            return False
        comentario = Comentario(contenido, usuario_id)
        comentario.modificar(contenido)
        self.db.ejecutar(
            "UPDATE comentarios SET contenido=? WHERE id=?",
            (comentario.contenido, comentario_id),
        )
        return True

    def eliminarAlbum(self, album_id: int, usuario_id: int) -> bool:
        if not self._esPropietario(album_id, usuario_id):
            return False
        self.db.ejecutar("DELETE FROM albumes WHERE id=?", (album_id,))
        return True

    def eliminarFoto(self, foto_id: int, usuario_id: int) -> str | None:
        foto = self.db.consultar_uno(
            "SELECT f.url,a.usuario_id FROM fotos f JOIN albumes a ON a.id=f.album_id "
            "WHERE f.id=?", (foto_id,)
        )
        if not foto or foto["usuario_id"] != usuario_id:
            return None
        self.db.ejecutar("DELETE FROM fotos WHERE id=?", (foto_id,))
        return foto["url"]

    def eliminarComentario(self, comentario_id: int, usuario_id: int,
                           motivo: str = "Eliminado por el autor") -> bool:
        comentario = self.db.consultar_uno(
            "SELECT c.usuario_id,a.usuario_id AS propietario_id FROM comentarios c "
            "JOIN fotos f ON f.id=c.foto_id JOIN albumes a ON a.id=f.album_id WHERE c.id=?",
            (comentario_id,),
        )
        if not comentario or usuario_id not in {
            comentario["usuario_id"], comentario["propietario_id"]
        }:
            return False
        self.db.ejecutar(
            "UPDATE comentarios SET eliminado=1,motivo_eliminacion=? WHERE id=?",
            (motivo, comentario_id),
        )
        return True

    def _esPropietario(self, album_id: int, usuario_id: int) -> bool:
        return bool(self.db.consultar_uno(
            "SELECT 1 FROM albumes WHERE id=? AND usuario_id=?", (album_id, usuario_id)
        ))

    def _tienePermiso(self, recurso_id: int, usuario_id: int, tipo: str,
                      por_foto: bool = False) -> bool:
        if por_foto:
            album = self.db.consultar_uno(
                "SELECT a.* FROM fotos f JOIN albumes a ON a.id=f.album_id WHERE f.id=?",
                (recurso_id,),
            )
        else:
            album = self.db.consultar_uno("SELECT * FROM albumes WHERE id=?", (recurso_id,))
        if not album:
            return False
        if album["usuario_id"] == usuario_id:
            return True
        permiso = album[f"permiso_{tipo}"]
        if permiso == "publico":
            return True
        if permiso == "privado":
            return False
        tabla = "album_grupos_visual" if tipo == "visual" else "album_grupos_comentario"
        return bool(self.db.consultar_uno(
            f"SELECT 1 FROM {tabla} ag JOIN grupo_miembros gm ON gm.grupo_id=ag.grupo_id "
            "WHERE ag.album_id=? AND gm.usuario_id=?",
            (album["id"], usuario_id),
        ))

    def _guardarGruposPermiso(self, album_id: int, usuario_id: int | None,
                              tabla: str, grupo_ids: list[int]):
        self.db.ejecutar(f"DELETE FROM {tabla} WHERE album_id=?", (album_id,))
        if usuario_id is None:
            album = self.db.consultar_uno("SELECT usuario_id FROM albumes WHERE id=?", (album_id,))
            usuario_id = album["usuario_id"] if album else -1
        for grupo_id in set(grupo_ids):
            if self.db.consultar_uno(
                "SELECT 1 FROM grupos WHERE id=? AND propietario_id=?",
                (grupo_id, usuario_id),
            ):
                self.db.ejecutar(
                    f"INSERT INTO {tabla}(album_id,grupo_id) VALUES (?,?)",
                    (album_id, grupo_id),
                )
