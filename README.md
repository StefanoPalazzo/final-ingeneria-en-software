# UMBook — Red Social

Proyecto final de Ingeniería de Software desarrollado con Flask, Jinja y SQLite siguiendo una arquitectura MVC en capas.

## Funcionalidades

- Registro e inicio de sesión con contraseñas seguras y sesión de 30 minutos.
- Búsqueda de usuarios, solicitudes por interfaz o enlace de email y gestión de amistades.
- Muros propios y de amigos con comentarios editables y permisos por grupos.
- Perfil, privacidad, fecha de cumpleaños y recordatorios automáticos.
- Álbumes con permisos por grupos, carga JPG/PNG de hasta 20 MB y comentarios editables.
- Grupos de hasta 255 amigos con administración de miembros y permisos.
- Notificaciones persistentes, sugerencias por amigos en común y emails diarios de cumpleaños.
- Moderación administrativa de usuarios y comentarios.

## Arquitectura y patrones

| Capa | Componentes |
|---|---|
| Presentación | Templates Jinja y CSS responsive |
| Controladores | `ControladorRegistro`, `ControladorAmistad`, `ControladorGrupos`, `ControladorAlbum` |
| Servicios | `ServicioUsuarios`, `ServicioAmistades`, `ServicioGrupos`, `ServicioAlbum` |
| Dominio | `Usuario`, `Grupo`, `Album`, `Muro`, `Foto`, `Comentario`, `Notificacion`, `SolicitudAmistad` |
| Persistencia | `BaseDeDatos` sobre SQLite |

Patrones del diseño: Singleton (`Administrador`), Factory (`NotificacionFactory`), Observer (`Observable`/`Observador`/`Muro`), Strategy (`Permiso`) y transiciones de estado en `SolicitudAmistad`.

El relevamiento normalizado está en [Requerimientos/Relevamiento Inicial UMBook.md](Requerimientos/Relevamiento%20Inicial%20UMBook.md).

La matriz entre diagramas y código, junto con las incoherencias detectadas, está en [docs/AUDITORIA_DIAGRAMAS.md](docs/AUDITORIA_DIAGRAMAS.md).

## Ejecución

```bash
cd Implementacion
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python run.py
```

Abrir [http://localhost:5000](http://localhost:5000).

La base `Implementacion/umbook.db` se crea y migra automáticamente. Para promover un usuario existente:

```bash
cd Implementacion
flask --app app hacer-admin nombre_de_usuario
```

En producción se debe definir `UMBOOK_SECRET_KEY`.

El envío real de email se activa con `UMBOOK_SMTP_HOST`, `UMBOOK_SMTP_PORT`,
`UMBOOK_SMTP_USER`, `UMBOOK_SMTP_PASSWORD`, `UMBOOK_SMTP_FROM` y
`UMBOOK_BASE_URL`. Sin esa configuración, el servicio usa un modo simulado y
muestra el mensaje en la consola para facilitar la demostración académica.

El proceso diario de cumpleaños puede programarse con cron o el scheduler del
servidor ejecutando:

```bash
cd Implementacion
flask --app app avisar-cumpleanos
```

El comando es idempotente: registra cada resumen por usuario y fecha para evitar
envíos duplicados.

## Pruebas

```bash
cd Implementacion
python -m unittest discover -s tests -v

# Cobertura de la capa de servicios (mínimo exigido: 80%)
cd ..
coverage run -m unittest discover -s Implementacion/tests
coverage report
```

Las pruebas automatizadas cubren autenticación, autorización de solicitudes, persistencia del token de email, álbumes, moderación, grupos y cumpleaños.
