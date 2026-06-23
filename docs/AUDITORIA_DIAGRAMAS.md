# Auditoría de coherencia entre diagramas e implementación

## Criterio aplicado

La implementación mantiene los nombres públicos definidos en el diagrama de clases y en los diagramas de secuencia. Los controladores conservan funciones en `camelCase` porque esos nombres forman parte del diseño entregado, aunque no sean la convención habitual de Python.

## Trazabilidad principal

| Diagrama | Implementación | Estado |
|---|---|---|
| `Usuario.registrarse` / `iniciarSesion` / `crearAlbum` / `comentarFoto` / `recibirNotificacion` | `modelos/usuario.py` y servicios que usan las entidades del dominio | Implementado |
| `Administrador.getInstance` / `deshabilitarUsuario` / `eliminarComentarios` | `modelos/administrador.py` y `controlador_admin.py` | Implementado en la interfaz administrativa |
| `Observable.agregarObservador` / `notificar` y `Observador.actualizar` | `modelos/observable.py`, `Usuario` y `Muro` | Implementado |
| `NotificacionFactory.crearNotificacion` | `modelos/notificacion.py`, usado por `ServicioAmistades` | Implementado |
| `Perfil.verMuro` / `configurarCumple` | `modelos/perfil.py` y rutas `/perfil` | Implementado |
| `Grupo.agregarAmigo` / `asignarPermisos` | `modelos/grupo.py`, `ServicioGrupos`, `ControladorGrupos` | Implementado |
| `Album.agregarFoto` / `definirPermisos` | `modelos/album.py`, `ServicioAlbum`, `ControladorAlbum` | Implementado |
| `Foto.agregarComentario` | `modelos/foto.py` y flujo de comentarios | Implementado |
| `Comentario.modificar` / `eliminar` | `modelos/comentario.py` y moderación | Eliminación funcional; modificación permanece en dominio |
| Secuencia `ControladorRegistro → ServicioUsuarios → BaseDeDatos` | `controlador_registro.py`, `servicio_usuarios.py`, `base_de_datos.py` | Coherente |
| Secuencia `ControladorAmistad → ServicioAmistades → BaseDeDatos/EmailService` | `controlador_amistad.py`, `servicio_amistades.py`, `email_service.py` | Coherente; token persistente |
| Secuencia `ControladorGrupos → ServicioGrupos → BaseDeDatos` | `controlador_grupos.py`, `servicio_grupos.py` | Coherente |
| Secuencia `ControladorAlbum → ServicioAlbum → BaseDeDatos` | `controlador_album.py`, `servicio_album.py` | Coherente |

## Incoherencias encontradas en los artefactos

1. **Plan de pruebas vs. implementación**: el plan menciona Angular, JWT, recursos REST y SQLAlchemy. El código y los diagramas de secuencia usan Flask, Jinja, sesiones y SQLite. No pueden considerarse simultáneamente la arquitectura real.
2. **Cantidad de patrones**: el README anterior decía "tres patrones", pero enumeraba cuatro (Singleton, Factory, Observer y Strategy). La propuesta de arquitectura además incluye State para `SolicitudAmistad`.
3. **Contraseña**: los requisitos no funcionales piden mayúscula y número; la interfaz pide 8 caracteres, minúscula y carácter especial; CU0001 indica 6 caracteres; el procedimiento usa `Hola123` (7 caracteres). Se aplicó el mínimo compatible documentado: 6 caracteres, una mayúscula y un número.
4. **Administrador**: el listado de actores dice que puede "eliminar usuarios", mientras el caso de uso y el diagrama especifican `deshabilitarUsuario`. Se implementó deshabilitación temporal de 6 horas, no borrado físico.
5. **Responder desde email**: el diagrama de secuencia exige aceptar o rechazar desde un enlace. La implementación original guardaba el token sólo en memoria y generaba una URL distinta de la ruta real. Ahora el token se persiste y se invalida tras usarlo.
6. **State**: la propuesta de patrones declara State para solicitud de amistad, pero el diagrama de clases no muestra clases de estado; sólo existe `SolicitudAmistad.estado`. Se conservaron los métodos `enviar`, `aceptar` y `rechazar`, pero no se inventó una jerarquía que no figura en el diseño.
7. **Notificaciones y cumpleaños**: aparecen en casos de uso, paquetes y colaboración, pero no tenían controlador ni interfaz funcional. Se agregaron manteniendo el flujo MVC.
8. **Infraestructura de archivos**: el diagrama de despliegue separa servidor web, servidor de archivos y base de datos. En el proyecto académico se usa almacenamiento local bajo `static/uploads`; para producción debería sustituirse por un servicio de objetos/archivos.
9. **Diagrama de clases de análisis**: la devolución docente del 29/06 lo marca como faltante. Existe modelo de negocio y clase de diseño, pero no un artefacto claramente identificado como clase de análisis.
10. **Numeración de casos**: el plan de pruebas reasigna IDs (por ejemplo CU0002 a subida de fotos) que no coinciden con la documentación general, donde iniciar sesión es el caso 2.

## Decisiones de implementación

- La autorización se valida en servicios y no sólo ocultando botones.
- Las contraseñas nuevas usan `scrypt`; los hashes SHA-256 anteriores se actualizan tras un login correcto.
- Las sesiones expiran tras 30 minutos de inactividad.
- Las fotos admiten JPG/PNG hasta 20 MB.
- Los grupos admiten hasta 255 miembros y sólo pueden incluir amigos del propietario.
- Los comentarios ofensivos se rechazan mediante una lista de palabras configurable en `ServicioAlbum`.

## Validación contra el relevamiento inicial completo

El relevamiento original aportado posteriormente aclara decisiones que los diagramas simplificaban:

- Los permisos de álbum y muro no son solamente `publico`/`privado`: deben seleccionar grupos concretos. La persistencia incorpora relaciones entre álbum/muro y grupos autorizados.
- Los comentarios propios deben poder modificarse y eliminarse; el propietario del contenido también puede eliminarlos.
- La eliminación administrativa conserva un mensaje visible con el motivo.
- La configuración de `n` días pertenece al usuario que consulta próximos cumpleaños, mientras el email diario usa siempre una ventana de siete días.
- Las sugerencias requieren estrictamente más de dos amigos en común.

Estas reglas se consideran fuente funcional primaria cuando el resto de los artefactos resulta ambiguo.
