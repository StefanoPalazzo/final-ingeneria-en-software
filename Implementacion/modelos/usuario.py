from modelos.observable import Observable
from modelos.muro import Muro
from modelos.perfil import Perfil
from modelos.album import Album
from modelos.foto import Foto
from modelos.comentario import Comentario
from modelos.notificacion import Notificacion


class Usuario(Observable):
    def __init__(self, nombre: str, apellido: str, email: str,
                 usuario: str, contraseña: str):
        super().__init__()
        self.nombre = nombre
        self.apellido = apellido
        self.email = email
        self.usuario = usuario
        self.contraseña = contraseña
        self.activo: bool = True
        self.diasRecordatorioCumple: int = 0
        self.amigos: list = []
        self.perfil = Perfil(Muro(0))

    def registrarse(self):
        self.activo = True

    def iniciarSesion(self, contraseña: str) -> bool:
        return self.contraseña == contraseña and self.activo

    def crearAlbum(self, nombre: str) -> Album:
        album = Album(nombre, 0)
        self.perfil.albums.append(album)
        return album

    def comentarFoto(self, foto: Foto, comentario: Comentario):
        foto.agregarComentario(comentario)

    def recibirNotificacion(self, notificacion: Notificacion):
        self.notificar("nueva_notificacion", notificacion)

    def actualizarPerfil(self, **kwargs):
        campos_permitidos = {"nombre", "apellido", "email",
                             "contraseña", "diasRecordatorioCumple"}
        for campo, valor in kwargs.items():
            if campo in campos_permitidos:
                setattr(self, campo, valor)
