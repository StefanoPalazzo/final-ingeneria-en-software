from modelos.foto import Foto
from modelos.permiso import Permiso, PermisoPublico


class Album:
    def __init__(self, nombre: str, usuario_id: int):
        self.nombre = nombre
        self.usuario_id = usuario_id
        self.fotos: list[Foto] = []
        self.permisoVisual: Permiso = PermisoPublico()
        self.permisoComentario: Permiso = PermisoPublico()

    def agregarFoto(self, foto: Foto):
        self.fotos.append(foto)

    def definirPermisos(self, permisoVisual: Permiso, permisoComentario: Permiso):
        self.permisoVisual = permisoVisual
        self.permisoComentario = permisoComentario
