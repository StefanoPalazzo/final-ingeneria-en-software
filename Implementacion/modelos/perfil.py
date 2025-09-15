from modelos.muro import Muro


class Perfil:
    def __init__(self, muro: Muro):
        self.muro = muro
        self.grupos: list = []
        self.albums: list = []

    def verMuro(self) -> list:
        return self.muro.mostrar()

    def configurarCumple(self, dias: int):
        pass  # delegado al Usuario via diasRecordatorioCumple
