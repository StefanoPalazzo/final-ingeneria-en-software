# Proyecto de Ingeniería: UMBook

## Objetivo académico

A partir del relevamiento inicial se debe transitar el ciclo de vida completo del desarrollo de software siguiendo el Proceso Unificado de Desarrollo y producir los artefactos necesarios para modelar e implementar el producto. La gestión del proyecto debe aplicar SCRUM, gestión de configuración y patrones de diseño en el flujo de diseño.

## Relevamiento inicial

UMBook es una red social para compartir fotos y mensajes entre sus miembros.

### Usuarios y amistades

- Un usuario se registra con nombre, apellido, email, usuario y contraseña.
- Puede buscar usuarios por nombre o apellido e invitarlos mediante una solicitud de amistad.
- La solicitud se recibe en el sitio y por email. El email contiene un enlace para aceptar o rechazarla.
- Un usuario puede eliminar a otro de su lista de amigos, impidiendo que realice actividades en su sitio.
- La página principal recomienda usuarios con más de dos amigos en común.

### Grupos y permisos

- Un usuario puede crear grupos para clasificar amigos.
- Los grupos permiten asignar permisos sobre álbumes y muros.

### Álbumes, fotos y comentarios

- Un usuario puede crear álbumes, asignarles un nombre, subir o eliminar fotos y agregar comentarios.
- Puede definir qué grupos ven cada álbum y qué grupos pueden comentar sus fotos.
- Puede eliminar comentarios de amigos en sus contenidos.
- Cada usuario puede crear, modificar y eliminar sus propios comentarios, tanto en su sitio como en el de sus amigos.

### Muro

- Los amigos pueden dejar comentarios en el muro de un usuario.
- El propietario define, mediante grupos, quién puede modificar o comentar su muro.

### Notificaciones y cumpleaños

- La página principal informa cumpleaños de amigos dentro de los próximos `n` días, configurados por el usuario.
- Notifica solicitudes de amistad, comentarios en fotos y actualizaciones de perfiles de amigos.
- Una vez al día envía un email con los cumpleaños de amigos dentro de los próximos siete días.

### Administración

- El administrador puede deshabilitar usuarios.
- Puede eliminar comentarios impropios de cualquier muro o álbum y debe dejar visible el motivo de eliminación.
