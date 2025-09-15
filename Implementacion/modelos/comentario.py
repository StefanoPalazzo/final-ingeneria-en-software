from datetime import datetime


class Comentario:
    def __init__(self, contenido: str, autor_id: int):
        self.contenido = contenido
        self.fecha = datetime.now()
        self.autor_id = autor_id

    def modificar(self, nuevo_contenido: str):
        self.contenido = nuevo_contenido

    def eliminar(self):
        self.contenido = None
