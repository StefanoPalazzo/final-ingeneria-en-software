from modelos.permiso import Permiso, PermisoPublico


class Grupo:
    def __init__(self, nombre: str, propietario_id: int):
        self.nombre = nombre
        self.propietario_id = propietario_id
        self.miembros: list = []
        self.permisoVisual: Permiso = PermisoPublico()
        self.permisoComentario: Permiso = PermisoPublico()

    def agregarAmigo(self, usuario_id: int):
        if usuario_id not in self.miembros:
            self.miembros.append(usuario_id)

    def asignarPermisos(self, permisoVisual: Permiso, permisoComentario: Permiso):
        self.permisoVisual = permisoVisual
        self.permisoComentario = permisoComentario
