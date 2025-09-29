import hashlib
from base_de_datos import BaseDeDatos


class ServicioUsuarios:
    def __init__(self, db: BaseDeDatos):
        self.db = db

    def _hashear(self, contraseña: str) -> str:
        return hashlib.sha256(contraseña.encode()).hexdigest()

    def registrar(self, nombre: str, apellido: str, email: str,
                  usuario: str, contraseña: str) -> dict | None:
        if self.db.consultar_uno(
            "SELECT id FROM usuarios WHERE email=? OR usuario=?", (email, usuario)
        ):
            return None
        uid = self.db.ejecutar(
            "INSERT INTO usuarios (nombre,apellido,email,usuario,contraseña) VALUES (?,?,?,?,?)",
            (nombre, apellido, email, usuario, self._hashear(contraseña)),
        )
        self.db.ejecutar("INSERT INTO muros (usuario_id) VALUES (?)", (uid,))
        return self.db.consultar_uno("SELECT * FROM usuarios WHERE id=?", (uid,))

    def iniciarSesion(self, usuario: str, contraseña: str) -> dict | None:
        return self.db.consultar_uno(
            "SELECT * FROM usuarios WHERE usuario=? AND contraseña=? AND activo=1",
            (usuario, self._hashear(contraseña)),
        )

    def buscarPorNombre(self, nombre: str) -> list:
        patron = f"%{nombre}%"
        return self.db.consultar(
            "SELECT id,nombre,apellido,usuario FROM usuarios "
            "WHERE (nombre LIKE ? OR apellido LIKE ?) AND activo=1",
            (patron, patron),
        )

    def obtenerPorId(self, uid: int) -> dict | None:
        return self.db.consultar_uno(
            "SELECT id,nombre,apellido,email,usuario,activo FROM usuarios WHERE id=?",
            (uid,),
        )

    def actualizarPerfil(self, uid: int, **kwargs) -> bool:
        campos = {k: v for k, v in kwargs.items()
                  if k in {"nombre", "apellido", "email"}}
        if not campos:
            return False
        sets = ", ".join(f"{c}=?" for c in campos)
        self.db.ejecutar(
            f"UPDATE usuarios SET {sets} WHERE id=?",
            (*campos.values(), uid),
        )
        return True

    def deshabilitar(self, uid: int):
        self.db.ejecutar("UPDATE usuarios SET activo=0 WHERE id=?", (uid,))
