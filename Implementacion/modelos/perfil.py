from modelos.muro import Muro


class Perfil:
    def __init__(self, muro: Muro):
        self.muro = muro
        self.grupos: list = []
        self.albums: list = []
        self.diasRecordatorioCumple: int = 0

    def verMuro(self) -> list:
        return self.muro.mostrar()

    def configurarCumple(self, dias: int):
        if dias < 0 or dias > 30:
            raise ValueError("Los días de recordatorio deben estar entre 0 y 30")
        self.diasRecordatorioCumple = dias
