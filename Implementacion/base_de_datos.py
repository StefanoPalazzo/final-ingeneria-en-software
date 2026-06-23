import sqlite3
from pathlib import Path


class BaseDeDatos:
    def __init__(self, ruta: str = "umbook.db"):
        self.ruta = str(Path(ruta))
        self._inicializar()

    def _conexion(self):
        conn = sqlite3.connect(self.ruta, timeout=10)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA journal_mode = WAL")
        return conn

    def _asegurar_columna(self, conn, tabla: str, columna: str, definicion: str):
        columnas = {fila["name"] for fila in conn.execute(f"PRAGMA table_info({tabla})")}
        if columna not in columnas:
            conn.execute(f"ALTER TABLE {tabla} ADD COLUMN {columna} {definicion}")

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
                dias_recordatorio_cumple INTEGER DEFAULT 0,
                fecha_nacimiento DATE,
                descripcion TEXT DEFAULT '',
                privacidad_perfil TEXT DEFAULT 'publico',
                deshabilitado_hasta TIMESTAMP,
                creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                ,es_admin INTEGER DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS muros (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER UNIQUE NOT NULL,
                permiso TEXT DEFAULT 'publico',
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS publicaciones_muro (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                contenido TEXT NOT NULL,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                eliminado INTEGER DEFAULT 0,
                motivo_eliminacion TEXT,
                muro_id INTEGER NOT NULL,
                autor_id INTEGER NOT NULL,
                FOREIGN KEY (muro_id) REFERENCES muros(id) ON DELETE CASCADE,
                FOREIGN KEY (autor_id) REFERENCES usuarios(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS solicitudes_amistad (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                estado TEXT DEFAULT 'pendiente',
                token TEXT UNIQUE,
                remitente_id INTEGER NOT NULL,
                destinatario_id INTEGER NOT NULL,
                FOREIGN KEY (remitente_id) REFERENCES usuarios(id) ON DELETE CASCADE,
                FOREIGN KEY (destinatario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
                CHECK (remitente_id <> destinatario_id)
            );
            CREATE TABLE IF NOT EXISTS amistades (
                usuario1_id INTEGER NOT NULL,
                usuario2_id INTEGER NOT NULL,
                PRIMARY KEY (usuario1_id, usuario2_id),
                FOREIGN KEY (usuario1_id) REFERENCES usuarios(id) ON DELETE CASCADE,
                FOREIGN KEY (usuario2_id) REFERENCES usuarios(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS grupos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                descripcion TEXT DEFAULT '',
                propietario_id INTEGER NOT NULL,
                permiso_visual TEXT DEFAULT 'privado',
                permiso_comentario TEXT DEFAULT 'privado',
                FOREIGN KEY (propietario_id) REFERENCES usuarios(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS grupo_miembros (
                grupo_id INTEGER NOT NULL,
                usuario_id INTEGER NOT NULL,
                PRIMARY KEY (grupo_id, usuario_id),
                FOREIGN KEY (grupo_id) REFERENCES grupos(id) ON DELETE CASCADE,
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS albumes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                descripcion TEXT DEFAULT '',
                usuario_id INTEGER NOT NULL,
                permiso_visual TEXT DEFAULT 'publico',
                permiso_comentario TEXT DEFAULT 'publico',
                fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS fotos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                titulo TEXT DEFAULT '',
                descripcion TEXT DEFAULT '',
                fecha_subida TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                album_id INTEGER NOT NULL,
                FOREIGN KEY (album_id) REFERENCES albumes(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS comentarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                contenido TEXT NOT NULL,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                eliminado INTEGER DEFAULT 0,
                motivo_eliminacion TEXT,
                foto_id INTEGER NOT NULL,
                usuario_id INTEGER NOT NULL,
                FOREIGN KEY (foto_id) REFERENCES fotos(id) ON DELETE CASCADE,
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS album_grupos_visual (
                album_id INTEGER NOT NULL,
                grupo_id INTEGER NOT NULL,
                PRIMARY KEY (album_id, grupo_id),
                FOREIGN KEY (album_id) REFERENCES albumes(id) ON DELETE CASCADE,
                FOREIGN KEY (grupo_id) REFERENCES grupos(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS album_grupos_comentario (
                album_id INTEGER NOT NULL,
                grupo_id INTEGER NOT NULL,
                PRIMARY KEY (album_id, grupo_id),
                FOREIGN KEY (album_id) REFERENCES albumes(id) ON DELETE CASCADE,
                FOREIGN KEY (grupo_id) REFERENCES grupos(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS muro_grupos_comentario (
                muro_id INTEGER NOT NULL,
                grupo_id INTEGER NOT NULL,
                PRIMARY KEY (muro_id, grupo_id),
                FOREIGN KEY (muro_id) REFERENCES muros(id) ON DELETE CASCADE,
                FOREIGN KEY (grupo_id) REFERENCES grupos(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS notificaciones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tipo TEXT NOT NULL,
                mensaje TEXT NOT NULL,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                leida INTEGER DEFAULT 0,
                usuario_id INTEGER NOT NULL,
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS emails_cumpleanos (
                usuario_id INTEGER NOT NULL,
                fecha DATE NOT NULL,
                PRIMARY KEY (usuario_id, fecha),
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE
            );
            CREATE INDEX IF NOT EXISTS idx_solicitudes_destino_estado
                ON solicitudes_amistad(destinatario_id, estado);
            CREATE INDEX IF NOT EXISTS idx_publicaciones_fecha
                ON publicaciones_muro(fecha DESC);
        """)
        migraciones = {
            "usuarios": {
                "fecha_nacimiento": "DATE",
                "descripcion": "TEXT DEFAULT ''",
                "privacidad_perfil": "TEXT DEFAULT 'publico'",
                "deshabilitado_hasta": "TIMESTAMP",
                "creado_en": "TIMESTAMP",
                "es_admin": "INTEGER DEFAULT 0",
            },
            "solicitudes_amistad": {"token": "TEXT"},
            "grupos": {"descripcion": "TEXT DEFAULT ''"},
            "albumes": {
                "descripcion": "TEXT DEFAULT ''",
                "fecha_creacion": "TIMESTAMP",
            },
            "fotos": {
                "titulo": "TEXT DEFAULT ''",
                "descripcion": "TEXT DEFAULT ''",
                "fecha_subida": "TIMESTAMP",
            },
            "comentarios": {
                "eliminado": "INTEGER DEFAULT 0",
                "motivo_eliminacion": "TEXT",
            },
            "notificaciones": {"leida": "INTEGER DEFAULT 0"},
            "publicaciones_muro": {
                "eliminado": "INTEGER DEFAULT 0",
                "motivo_eliminacion": "TEXT",
            },
        }
        for tabla, columnas in migraciones.items():
            for columna, definicion in columnas.items():
                self._asegurar_columna(conn, tabla, columna, definicion)
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_notificaciones_usuario "
            "ON notificaciones(usuario_id, leida, fecha DESC)"
        )
        conn.commit()
        conn.close()

    def ejecutar(self, sql: str, params: tuple = ()) -> int:
        conn = self._conexion()
        try:
            cursor = conn.execute(sql, params)
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()

    def consultar(self, sql: str, params: tuple = ()) -> list:
        conn = self._conexion()
        try:
            rows = conn.execute(sql, params).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def consultar_uno(self, sql: str, params: tuple = ()):
        conn = self._conexion()
        try:
            row = conn.execute(sql, params).fetchone()
            return dict(row) if row else None
        finally:
            conn.close()
