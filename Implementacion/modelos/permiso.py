from abc import ABC, abstractmethod


class Permiso(ABC):
    @abstractmethod
    def puedeVer(self) -> bool:
        pass

    @abstractmethod
    def puedeComentar(self) -> bool:
        pass


class PermisoPublico(Permiso):
    def puedeVer(self) -> bool:
        return True

    def puedeComentar(self) -> bool:
        return True


class PermisoPrivado(Permiso):
    def puedeVer(self) -> bool:
        return False

    def puedeComentar(self) -> bool:
        return False
