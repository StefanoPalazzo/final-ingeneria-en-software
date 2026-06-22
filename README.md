# UMBook — Red Social

Proyecto final de Ingeniería en Software — Grupo 2.  
Aplicación web de red social desarrollada con metodología **Proceso Unificado (RUP)**.

---

## Descripción

UMBook es una red social que permite a los usuarios registrarse, conectarse con amigos, crear álbumes de fotos y administrar grupos. El sistema implementa tres patrones de diseño clásicos:

| Patrón | Clase |
|---|---|
| Singleton | `Administrador` |
| Factory | `NotificacionFactory` |
| Observer | `Observable` / `Observador` / `Muro` |
| Strategy | `Permiso` / `PermisoPublico` / `PermisoPrivado` |

---

## Arquitectura

El proyecto sigue el patrón **MVC** en capas:

```
Presentación  →  Templates HTML (Jinja2)
Controladores →  ControladorRegistro, ControladorAmistad, ControladorGrupos, ControladorAlbum
Servicios     →  ServicioUsuarios, ServicioAmistades, ServicioGrupos, ServicioAlbum
Modelos       →  Usuario, Grupo, Album, Muro, Foto, Comentario, Notificacion, SolicitudAmistad
Base de datos →  BaseDeDatos (SQLite)
```

---

## Estructura del proyecto

```
├── Analisis/                  Diagramas de paquetes y colaboración
├── Diseño/                    Diagramas de clases, secuencia, estados y despliegue
├── Requerimientos/            Casos de uso, interfaces e interfaces de usuario
├── Prueba/                    Plan, procedimientos y casos de prueba
└── Implementacion/
    ├── modelos/               Clases del dominio
    │   ├── usuario.py
    │   ├── administrador.py   Singleton
    │   ├── perfil.py
    │   ├── grupo.py
    │   ├── album.py
    │   ├── muro.py
    │   ├── foto.py
    │   ├── comentario.py
    │   ├── notificacion.py    Factory
    │   ├── solicitud_amistad.py
    │   ├── observable.py      Observer
    │   └── permiso.py         Strategy
    ├── servicios/             Lógica de negocio
    │   ├── servicio_usuarios.py
    │   ├── servicio_amistades.py
    │   ├── servicio_grupos.py
    │   └── servicio_album.py
    ├── controladores/         Rutas Flask (Blueprints)
    │   ├── controlador_registro.py
    │   ├── controlador_amistad.py
    │   ├── controlador_grupos.py
    │   └── controlador_album.py
    ├── templates/             Vistas HTML
    ├── base_de_datos.py       Wrapper SQLite
    ├── email_service.py       Servicio de email
    ├── app.py                 Aplicación Flask
    ├── run.py                 Punto de entrada
    └── requirements.txt
```

---

## Casos de uso implementados

1. **Registrar usuario** — con validación de campos y contraseña (mín. 1 mayúscula + 1 número)
2. **Iniciar sesión** — autenticación con usuario y contraseña
3. **Buscar usuario** — por nombre o apellido
4. **Enviar solicitud de amistad** — con notificación por email
5. **Aceptar / Rechazar solicitud** — gestión de solicitudes pendientes
6. **Publicar en el muro** — publicaciones visibles para amigos
7. **Crear álbum de fotos** — con permisos público/privado
8. **Agregar fotos** — a un álbum existente
9. **Crear grupo** — y agregar amigos como miembros

---

## Instalación y ejecución

### Requisitos
- Python 3.11 o superior

### Pasos

```bash
# 1. Clonar el repositorio
git clone git@github.com:emilianomassolin/final-ingeneria-en-software.git
cd final-ingeneria-en-software/Implementacion

# 2. Crear entorno virtual
python3 -m venv venv
source venv/bin/activate        # Linux / Mac
venv\Scripts\activate           # Windows

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Ejecutar la aplicación
python run.py
```

Abrí el navegador en **http://localhost:5000**

> La base de datos `umbook.db` se crea automáticamente en el primer arranque.

---

## Tecnologías

- **Python 3** — lenguaje principal
- **Flask** — framework web
- **SQLite** — base de datos
- **Jinja2** — motor de templates HTML

---

## Equipo

Grupo 2 — Ingeniería en Software
