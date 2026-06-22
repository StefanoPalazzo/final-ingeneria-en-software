from modelos.comentario import Comentario


class Foto:
    def __init__(self, url: str):
        self.url = url
        self.comentarios: list[Comentario] = []

    def agregarComentario(self, comentario: Comentario):
        self.comentarios.append(comentario)
