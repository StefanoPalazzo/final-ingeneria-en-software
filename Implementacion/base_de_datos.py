import sqlite3
from pathlib import Path


class BaseDeDatos:
    def __init__(self, ruta: str = "umbook.db"):
        self.ruta = ruta
        self._inicializar()

    def _conexion(self):
        conn = sqlite3.connect(self.ruta)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def _inicializar(self):
        conn = self._conexion()
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                apellido TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                usuario TEXT UNIQUE NOT NULL,
                contraseña TEXT NOT NULL,
                activo INTEGER DEFAULT 1,
                dias_recordatorio_cumple INTEGER DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS muros (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER NOT NULL,
                permiso TEXT DEFAULT 'publico',
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
            );
            CREATE TABLE IF NOT EXISTS publicaciones_muro (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                contenido TEXT,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                muro_id INTEGER NOT NULL,
                autor_id INTEGER NOT NULL,
                FOREIGN KEY (muro_id) REFERENCES muros(id),
                FOREIGN KEY (autor_id) REFERENCES usuarios(id)
            );
            CREATE TABLE IF NOT EXISTS solicitudes_amistad (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                estado TEXT DEFAULT 'pendiente',
                remitente_id INTEGER NOT NULL,
                destinatario_id INTEGER NOT NULL,
                FOREIGN KEY (remitente_id) REFERENCES usuarios(id),
                FOREIGN KEY (destinatario_id) REFERENCES usuarios(id)
            );
            CREATE TABLE IF NOT EXISTS amistades (
                usuario1_id INTEGER NOT NULL,
                usuario2_id INTEGER NOT NULL,
                PRIMARY KEY (usuario1_id, usuario2_id),
                FOREIGN KEY (usuario1_id) REFERENCES usuarios(id),
                FOREIGN KEY (usuario2_id) REFERENCES usuarios(id)
            );
            CREATE TABLE IF NOT EXISTS grupos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                propietario_id INTEGER NOT NULL,
                permiso_visual TEXT DEFAULT 'publico',
                permiso_comentario TEXT DEFAULT 'publico',
                FOREIGN KEY (propietario_id) REFERENCES usuarios(id)
            );
            CREATE TABLE IF NOT EXISTS grupo_miembros (
                grupo_id INTEGER NOT NULL,
                usuario_id INTEGER NOT NULL,
                PRIMARY KEY (grupo_id, usuario_id),
                FOREIGN KEY (grupo_id) REFERENCES grupos(id),
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
            );
            CREATE TABLE IF NOT EXISTS albumes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                usuario_id INTEGER NOT NULL,
                permiso_visual TEXT DEFAULT 'publico',
                permiso_comentario TEXT DEFAULT 'publico',
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
            );
            CREATE TABLE IF NOT EXISTS fotos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                album_id INTEGER NOT NULL,
                FOREIGN KEY (album_id) REFERENCES albumes(id)
            );
            CREATE TABLE IF NOT EXISTS comentarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                contenido TEXT NOT NULL,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                foto_id INTEGER NOT NULL,
                usuario_id INTEGER NOT NULL,
                FOREIGN KEY (foto_id) REFERENCES fotos(id),
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
            );
            CREATE TABLE IF NOT EXISTS notificaciones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tipo TEXT NOT NULL,
                mensaje TEXT NOT NULL,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                usuario_id INTEGER NOT NULL,
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
            );
        """)
        conn.commit()
        conn.close()

    def ejecutar(self, sql: str, params: tuple = ()) -> int:
        conn = self._conexion()
        cursor = conn.execute(sql, params)
        conn.commit()
        last_id = cursor.lastrowid
        conn.close()
        return last_id

    def consultar(self, sql: str, params: tuple = ()) -> list:
        conn = self._conexion()
        rows = conn.execute(sql, params).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def consultar_uno(self, sql: str, params: tuple = ()):
        conn = self._conexion()
        row = conn.execute(sql, params).fetchone()
        conn.close()
        return dict(row) if row else None
