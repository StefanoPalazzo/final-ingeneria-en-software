from modelos.comentario import Comentario
from modelos.usuario import Usuario


class Administrador:
    _instancia = None

    def __new__(cls):
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
        return cls._instancia

    @staticmethod
    def getInstance() -> "Administrador":
        if Administrador._instancia is None:
            Administrador()
        return Administrador._instancia

    def deshabilitarUsuario(self, usuario: Usuario):
        usuario.activo = False

    def eliminarComentarios(self, comentario: Comentario):
        comentario.eliminar()
