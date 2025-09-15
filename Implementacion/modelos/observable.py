from abc import ABC, abstractmethod


class Observador(ABC):
    @abstractmethod
    def actualizar(self, evento: str, datos=None):
        pass


class Observable:
    def __init__(self):
        self._observadores = []

    def agregarObservador(self, observador: Observador):
        self._observadores.append(observador)

    def notificar(self, evento: str, datos=None):
        for obs in self._observadores:
            obs.actualizar(evento, datos)
