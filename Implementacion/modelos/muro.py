from modelos.observable import Observador
from modelos.permiso import Permiso, PermisoPublico


class Muro(Observador):
    def __init__(self, usuario_id: int):
        self.usuario_id = usuario_id
        self.publicaciones: list = []
        self.permiso: Permiso = PermisoPublico()

    def mostrar(self) -> list:
        return self.publicaciones

    def actualizar(self, evento: str, datos=None):
        if datos:
            self.publicaciones.insert(0, datos)
