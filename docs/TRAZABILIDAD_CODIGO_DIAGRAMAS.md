# Trazabilidad estricta entre diagramas y código

## Resultado de la auditoría

No existe una correspondencia global 1 a 1 entre todos los gráficos porque varios artefactos se contradicen entre sí o representan niveles distintos de abstracción. Por ejemplo, el mismo concepto aparece como `ControlRegistro`, `Controlador Registro`, `ControladorRegistro` y `controlador de Amistades`; convertir todos esos rótulos en clases haría imposible y menos claro el código.

La decisión aplicada es:

1. Los nombres con sintaxis de clase o método en un diagrama de diseño o secuencia se comparan carácter por carácter.
2. Los textos narrativos de casos de uso, subsistemas, paquetes y colaboraciones se comparan por comportamiento, no se convierten en identificadores Python.
3. Cuando un gráfico contradice el relevamiento o una separación razonable de responsabilidades, se conserva el código correcto y se marca el gráfico para corregir.
4. Los gráficos originales no se eliminan. Las versiones `_corregido` siguen siendo propuestas y no deben reemplazar a los originales hasta resolver los puntos indicados en este informe.

### Cambio de código realizado

El diagrama de clases original usa `Administrador.eliminarComentario()`. El código decía `eliminarComentarios()`, en plural, aunque opera sobre un solo comentario. Se adoptó el nombre original coherente:

- `Administrador.eliminarComentario(comentario)`
- `ControladorAdmin.eliminarComentario(comentario_id)`
- endpoint Flask `admin.eliminarComentario`

También se conservó y verificó la validación del motivo de moderación en el servidor: mínimo 6 caracteres, contenido original conservado, marca de eliminación y motivo visible. Esta decisión coincide con el relevamiento y no depende solamente del `minlength` del HTML.

## Qué fuente manda cuando hay diferencias

| Tema | Fuente principal | Motivo |
|---|---|---|
| Reglas de negocio | `Requerimientos/Relevamiento Inicial UMBook.md` | Es el enunciado base del proyecto. |
| Nombres de casos de uso | `Documentacion Casos de uso.docx` y `Listado de casos de uso y actores.pdf` | Son nombres públicos, no necesariamente métodos. |
| Nombres de clases y métodos | Diagrama de diseño válido + código ejecutable | La igualdad literal sólo tiene sentido para identificadores. |
| Arquitectura real | `Implementacion/` y pruebas | La aplicación usa Flask, Jinja, sesiones, SQL directo y SQLite. |
| Observaciones docentes | `Grupo 2 - Corrección 29_6_25.docx` | Indica qué artefactos faltaban, no vuelve correcto automáticamente su contenido actual. |
| Wireframes | `Requerimientos/Interfaces/*.pdf` | Son referencias visuales; contienen funciones fuera del alcance. |

## Estado de todos los diagramas relevantes

### Análisis

| Archivo | Estado | Veredicto y acción |
|---|---|---|
| `Analisis/Diagrama de Clases de Analisis.png` | Conceptual, no literal | BCE válido a alto nivel. `Album / Foto` y `Muro / Comentario` agrupan dos entidades; `BaseDeDatos` es infraestructura. No se deben crear clases con barras. |
| `Analisis/Diagrama de Clases de Analisis_corregido.png` | Corregido | Conserva el modelo BCE del original, elimina `- UMBook`, separa `Álbum`, `Foto`, `Muro` y `Comentario`, y evita flechas superpuestas. Los nombres `Control*` permanecen conceptuales de análisis: no son un contrato literal de Python. |
| `Analisis/Diagrama de Paquetes.pdf` | Conceptual válido | Sus textos son responsabilidades. Las dependencias UML deberían ser discontinuas con punta abierta. |
| `Analisis/Diagramas de Colaboración/login_y_registro.pdf` | Narrativo | `Buscar`, `Guardar`, `Registrar` y `mostrar` no son firmas. El flujo es comprensible pero simplificado. |
| `Analisis/Diagramas de Colaboración/busqueda_y_solicitud_amistad.pdf` | Incoherente | Faltan mensajes 7 y 8, email y entidad solicitud. `Perfil` no debe actuar como repositorio ni como receptor de la solicitud. |
| `Analisis/Diagramas de Colaboración/grupos.pdf` | Parcial | Duplica `Controlador Grupos` y en Gestión invierte el recorrido BCE al enviar una operación desde el control hacia la interfaz. |
| `Analisis/Diagramas de Colaboración/albumes_y_comentarios.pdf` | Demasiado genérico | `Accion`, `Solicitar` y `Actualizar` no permiten trazabilidad; `Comentarios` debería ser singular si representa una clase. |
| `Analisis/Diagramas de Colaboración/modificar_perfil_usuario.pdf` | Conceptual válido | El recorrido actor → interfaz → control → entidad es correcto; los mensajes no son firmas. |
| `Analisis/Diagramas de Colaboración/publicar_foto.pdf` | Incoherente | `selecciona fotos` es responsabilidad del usuario/interfaz, no del controlador. Faltan `Foto`, archivos y errores. |
| `Analisis/Diagramas de Colaboración/Friend_request_y_notificaciones.drawio` | Incoherente | Mezcla inglés/español, plural/singular y hace que la interfaz configure al `Timer`. Varias flechas no están ancladas. |
| `Analisis/Diagramas de Colaboración/colaboracion.drawio` | Incoherente | Conviven `Album`/`album`, `IU_Album`/`IU_album`, `Fotos` y `Controladoreditor album`; hay direcciones BCE invertidas. |

### Diseño

| Archivo | Estado | Veredicto y acción |
|---|---|---|
| `Diseño/Diagrama de Subsistemas.png` y `.pdf` | Original conservado | Mezcla capas, dominios y recursos externos. La versión `Diseño/Diagrama de Subsistemas_corregido.png` ordena las dependencias de Presentación, Controladores, Servicios, Persistencia, Archivos y Email sin flechas superpuestas. |
| `Diseño/Diagrama de despliegue.drawio` | Original conservado | `Diseño/Diagrama de despliegue_corregido.png` muestra dispositivo/navegador, Flask, SQLite y archivos; distingue HTTP, SQL y el almacenamiento local. |
| `Diseño/Diagrama de estados.drawio` | Original conservado | `Diseño/Diagrama de estados_corregido.png` separa estados de transiciones, corrige los textos y representa rutas válidas e inválidas sin cruces visuales. |
| `Diseño/MVC.drawio` | Original conservado | `Diseño/MVC_corregido.png` usa la arquitectura real: Navegador → templates/Jinja2 → `Controlador*` → `Servicio*` → modelos/`BaseDeDatos`/SQLite. |
| `Diseño/propuesta patrones de diseño.drawio` | Original conservado | `Diseño/propuesta patrones de diseño_corregido.png` separa MVC/Factory (integrados), State/Strategy (parciales) y Observer/Singleton (didácticos, fuera del flujo web). |
| `Diseño/diagrama de clase c patron de diseño.png` | Canon de nombres, no de relaciones/firmas | Todas sus clases existen. Se corrigió `eliminarComentario`. El gráfico omite argumentos y varios atributos requeridos; sus relaciones Observer son incoherentes con el negocio. |
| `Diseño/diagrama de clase c patron de diseño_corregido.png` | Corregido | Mantiene el estilo de cajas del original y aplica visibilidad `+`/`-`. Usa `eliminarComentario`, `Usuario`→`Observable`, `Muro`→`Observador`, interfaces para `Observador`/`Permiso`, y muestra `__new__(cls)` y `Foto.__init__(url: str)` sin desborde. |

### Secuencias

Los cinco originales usan mensajes narrativos, por lo que no obligan a crear métodos llamados `Validar campos` o `Guardar grupo`. Sí son literales los participantes `ControladorRegistro`, `ControladorAmistad`, `ControladorGrupos`, `ControladorAlbum`, `ServicioUsuarios`, `ServicioAmistades`, `ServicioGrupos`, `ServicioAlbum`, `BaseDeDatos` y `EmailService`; todos existen en el código actual.

| Caso | Estado de la versión `_corregido` | Correspondencia real |
|---|---|---|
| 1 Registrar usuario | Corregido | `POST /registro` → `ControladorRegistro.registro()` → `ServicioUsuarios.registrar(...)` → `BaseDeDatos.consultar_uno(...)`/`ejecutar(...)`. |
| 2 Enviar solicitud | Corregido | `ControladorAmistad.enviarSolicitud()` → `ServicioAmistades.enviarSolicitud(...)`; las consultas SQL se rotulan como operaciones de `BaseDeDatos`, no como métodos inventados. |
| 3 Responder por email | Corregido | Email entrega el enlace al usuario; el navegador inicia GET/POST; `ControladorAmistad.responderSolicitudDesdeEmail(token)` delega en `ServicioAmistades.responderSolicitudPorToken(token, aceptar)`. |
| 4 Crear grupo | Corregido | `ControladorGrupos.crearGrupo()` usa `ServicioGrupos.crearGrupo(...)` y repite `agregarAmigo(...)` por cada miembro recibido. |
| 5 Crear álbum | Corregido | `ControladorAlbum.crearAlbum()` y `agregarFoto(album_id)` llaman a `ServicioAlbum`. Antes de `archivo.save()`, el controlador obtiene el álbum y valida que el usuario sea propietario. |

### Requerimientos

| Archivo | Estado | Veredicto y acción |
|---|---|---|
| `Requerimientos/Diagrama casos de uso.drawio` | Original conservado | `Requerimientos/Diagrama casos de uso_corregido.png` elimina inclusiones falsas, conserva el límite del sistema, diferencia Usuario/Administrador/Timer y deja sólo dependencias que se pueden explicar. |
| `Requerimientos/Modelo de negocio.png` | Es un diagrama de clases conceptual | No debe ser contrato de código: mezcla tipos y operaciones, omite IDs y destinatario/remitente, duplica `Foto.comentario` con la relación a `Comentario`. Agregar relaciones de permisos por grupos y muro–comentarios. |

## Galería usada en la comparación

### Clases de análisis

![Clases de análisis original](<../Analisis/Diagrama de Clases de Analisis.png>)

![Clases de análisis corregido](<../Analisis/Diagrama de Clases de Analisis_corregido.png>)

### Clases de diseño

![Clases de diseño original](<../Diseño/diagrama de clase c patron de diseño.png>)

![Clases de diseño corregido](<../Diseño/diagrama de clase c patron de diseño_corregido.png>)

### Secuencias originales y corregidas

![Caso 1 original](<../Diseño/Diagramas de Secuencia/diagrama de secuencia - Caso 1 - Registrar Usuario.png>)

![Caso 1 corregido](<../Diseño/Diagramas de Secuencia/diagrama de secuencia - Caso 1 - Registrar Usuario_corregido.png>)

![Caso 2 original](<../Diseño/Diagramas de Secuencia/diagrama de secuencia - Caso 2 - Enviar Solicitud de Amistad.png>)

![Caso 2 corregido](<../Diseño/Diagramas de Secuencia/diagrama de secuencia - Caso 2 - Enviar Solicitud de Amistad_corregido.png>)

![Caso 3 original](<../Diseño/Diagramas de Secuencia/diagrama de secuencia - Caso 3 - Aceptar o rechazar solicitud desde Email.png>)

![Caso 3 corregido](<../Diseño/Diagramas de Secuencia/diagrama de secuencia - Caso 3 - Aceptar o rechazar solicitud desde Email_corregido.png>)

![Caso 4 original](<../Diseño/Diagramas de Secuencia/diagrama de secuencia - Caso 4 - Crear Grupo y Asignar Amigos.png>)

![Caso 4 corregido](<../Diseño/Diagramas de Secuencia/diagrama de secuencia - Caso 4 - Crear Grupo y Asignar Amigos_corregido.png>)

![Caso 5 original](<../Diseño/Diagramas de Secuencia/diagrama de secuencia - Caso 5 - Crear Álbum de Fotos.png>)

![Caso 5 corregido](<../Diseño/Diagramas de Secuencia/diagrama de secuencia - Caso 5 - Crear Álbum de Fotos_corregido.png>)

### Subsistemas y dominio

![Diagrama de subsistemas](<../Diseño/Diagrama de Subsistemas.png>)

![Diagrama de subsistemas corregido](<../Diseño/Diagrama de Subsistemas_corregido.png>)

![MVC corregido](<../Diseño/MVC_corregido.png>)

![Estados corregido](<../Diseño/Diagrama de estados_corregido.png>)

![Despliegue corregido](<../Diseño/Diagrama de despliegue_corregido.png>)

![Patrones corregido](<../Diseño/propuesta patrones de diseño_corregido.png>)

![Casos de uso corregido](<../Requerimientos/Diagrama casos de uso_corregido.png>)

![Modelo de negocio actual](<../Requerimientos/Modelo de negocio.png>)

## Recorridos reales para explicar en la exposición

### Registrar usuario

```text
registro.html
  → ControladorRegistro.registro()
  → ServicioUsuarios.registrar(nombre, apellido, email, usuario, contraseña, fecha_nacimiento=None)
  → BaseDeDatos.consultar_uno(...) para comprobar email/usuario
  → Usuario(nombre, apellido, email, usuario, contraseña)
  → Usuario.registrarse()
  → BaseDeDatos.ejecutar(...) en usuarios y muros
  → redirect(url_for("registro.login"))
```

### Buscar y enviar solicitud

```text
buscar.html
  → ControladorAmistad.buscar()
  → ServicioUsuarios.buscarPorNombre(nombre, excluir_id)
  → ControladorAmistad.enviarSolicitud(destinatario_id)
  → ServicioAmistades.enviarSolicitud(remitente_id, destinatario_id)
  → SolicitudAmistad.enviar()
  → EmailService.enviarSolicitudAmistad(email_destino, remitente, token)
  → NotificacionFactory.crearNotificacion(tipo, mensaje)
  → BaseDeDatos.ejecutar(...)
```

### Responder desde email

```text
GET/POST /amistad/responder/<token>
  → ControladorAmistad.responderSolicitudDesdeEmail(token)
  → ServicioAmistades.responderSolicitudPorToken(token, aceptar)
  → ServicioAmistades.responderSolicitud(solicitud_id, aceptar, usuario_id=None)
  → SolicitudAmistad.aceptar() o SolicitudAmistad.rechazar()
  → actualización de solicitudes, amistades y notificaciones
```

### Crear grupo

```text
grupos.html
  → ControladorGrupos.crearGrupo()
  → ServicioGrupos.crearGrupo(nombre, propietario_id, descripcion, permiso_visual, permiso_comentario)
  → Grupo(...)
  → ServicioGrupos.agregarAmigo(grupo_id, usuario_id, propietario_id)
  → Grupo.agregarAmigo(usuario_id)
  → BaseDeDatos.ejecutar(...)
```

Los campos `permiso_visual` y `permiso_comentario` en `Grupo` son una extensión técnica discutible: el relevamiento usa grupos para asignar permisos a álbumes/muros, no define privacidad propia del grupo.

### Crear álbum y subir foto

```text
album.html
  → ControladorAlbum.crearAlbum()
  → ServicioAlbum.crearAlbum(...)
  → Album.definirPermisos(...)
  → ServicioAlbum.definirPermisos(...)
  → BaseDeDatos.ejecutar(...)

album.html
  → ControladorAlbum.agregarFoto(album_id)
  → ServicioAlbum.obtenerAlbum(album_id, usuario_id) y validación de propiedad
  → archivo local o URL
  → ServicioAlbum.agregarFoto(album_id, url, usuario_id, titulo, descripcion)
  → Foto(url)
  → BaseDeDatos.ejecutar(...)
```

### Comentar y moderar

```text
ControladorAlbum.comentarFoto(foto_id)
  → ServicioAlbum.agregarComentario(foto_id, contenido, usuario_id)
  → Comentario(contenido, autor_id)

ControladorAdmin.eliminarComentario(comentario_id)
  → valida motivo de al menos 6 caracteres
  → BaseDeDatos.ejecutar(...)
  → conserva contenido y guarda motivo_eliminacion
```

### Muro y actualización de la web

```text
ControladorRegistro.publicar()
  → ServicioUsuarios.publicarEnMuro(autor_id, propietario_id, contenido)
  → BaseDeDatos.ejecutar(...)
  → redirect
  → nuevo GET
  → ControladorRegistro.home() consulta servicios/BD
  → render_template(...) vuelve a renderizar Jinja
```

No hay WebSocket ni actualización en tiempo real. La web refleja los cambios mediante POST–Redirect–GET o al recargar. El patrón Observer no es el mecanismo que actualiza el navegador.

## Patrones: qué está realmente integrado

| Patrón | Estado real | Evidencia |
|---|---|---|
| MVC / capas | Integrado | Jinja → `Controlador*` → `Servicio*` → `BaseDeDatos`. |
| Factory | Integrado | `ServicioAmistades` usa `NotificacionFactory.crearNotificacion(tipo, mensaje)`. |
| State | Parcial | `SolicitudAmistad.enviar/aceptar/rechazar` modifica estado, pero no existe una jerarquía de objetos Estado. |
| Strategy | Parcial/didáctico | Existen `Permiso`, `PermisoPublico`, `PermisoPrivado`, pero la autorización real usa strings y SQL en `_tienePermiso`/`puedeComentarMuro`. |
| Observer | No integrado al runtime web | No hay llamadas a `agregarObservador`; `Usuario.recibirNotificacion` no se usa en el flujo persistente. |
| Singleton | Demostración didáctica, no runtime | `Administrador.getInstance()` existe, pero el panel usa `ControladorAdmin`, `ServicioUsuarios` y SQL. No hace falta un singleton para que Flask administre usuarios. |

## Documentos no alineados con la aplicación

1. `Prueba/Plan_de_Pruebas.docx` describe Angular, JWT, REST, SQLAlchemy y Mockito. Debe reescribirse para Flask, Jinja, sesiones, SQLite/SQL y `unittest`; no se debe cambiar la aplicación para copiar ese plan.
2. `Prueba/Casos de Prueba.xlsx` tiene 113 filas contando bloques duplicados y 102 casos sin ellos. Duplica CU14 y CU7 y contiene estados iniciales vagos o contradictorios.
3. `Prueba/Procedimiento de Pruebas - UMBook.docx` confunde CU05, omite CU13 y mezcla CU17/CU18.
4. `docs/AUDITORIA_DIAGRAMAS.md` quedó desactualizado: presenta como implementados patrones que sólo existen de forma parcial y afirma coherencia donde aún hay diferencias literales.
5. Los wireframes incluyen Follow/Followers/likes/login social y políticas de contraseña de 8 o 12 caracteres, funciones no aprobadas por el relevamiento.

## Preguntas probables del profesor

**¿Por qué no todo se llama igual que en los casos de uso?**
Porque `Registrar usuario` es lenguaje de negocio. La llamada concreta depende de la capa: `ControladorRegistro.registro()`, `ServicioUsuarios.registrar(...)` y `Usuario.registrarse()`. Cada flecha debe usar el método exacto del receptor.

**¿Cuál es la arquitectura?**
Flask recibe HTTP; Jinja renderiza; los controladores traducen formulario/sesión; los servicios aplican reglas; `BaseDeDatos` ejecuta SQL sobre SQLite.

**¿Cómo se actualiza la web sin Observer?**
Después de un POST se persiste, se redirige y el siguiente GET consulta nuevamente SQLite. Observer no es necesario para una recarga HTTP.

**¿Por qué no usar Singleton de verdad?**
No hay un recurso único en memoria que deba compartirse. El administrador es un rol persistido por usuario; forzar Singleton acoplaría la lógica sin aportar al proyecto.

**¿Qué patrón está realmente demostrado de punta a punta?**
Factory. La solicitud usa servicio, crea la notificación mediante `NotificacionFactory` y la persiste.

**¿Qué significa permiso por grupo?**
El grupo clasifica amigos. El álbum o muro referencia qué grupos pueden ver o comentar; el grupo no es el recurso protegido.

**¿La contraseña está cifrada?**
No de forma reversible: se guarda un hash seguro. Decir “cifrada” sería técnicamente impreciso.

## Verificación reproducible

Desde `Implementacion/`:

```bash
./venv/bin/python -m unittest discover -s tests -v
./venv/bin/python -m compileall -q app.py base_de_datos.py email_service.py controladores servicios modelos
```

Desde la raíz:

```bash
git diff --check
grep -R "eliminarComentarios" Implementacion
```

Resultado de esta revisión: 17 pruebas funcionales correctas, compilación correcta y ninguna referencia restante a `eliminarComentarios`.

## Versiones regeneradas

Se preservaron todos los originales. Las propuestas exportadas en PNG son:

- `Analisis/Diagrama de Clases de Analisis_corregido.png`
- `Diseño/diagrama de clase c patron de diseño_corregido.png`
- Los cinco `Diseño/Diagramas de Secuencia/*_corregido.png`
- `Diseño/Diagrama de Subsistemas_corregido.png`
- `Diseño/Diagrama de despliegue_corregido.png`
- `Diseño/Diagrama de estados_corregido.png`
- `Diseño/MVC_corregido.png`
- `Diseño/propuesta patrones de diseño_corregido.png`
- `Requerimientos/Diagrama casos de uso_corregido.png`

Los diagramas de paquetes, colaboración y modelo de negocio se mantienen como artefactos conceptuales del análisis; corregirlos exigiría inventar interacciones que no forman parte del código ni del relevamiento.
