# Validación visual de UMBook

## Método

- Referencias aceptadas: `docs/design-concepts/umbook-home.png`, `umbook-albums-groups.png` y `umbook-auth-mobile.png`.
- Navegador: Browser/IAB sobre Flask local.
- Escritorio: viewport nativo de referencia `1536x1024`.
- Móvil: viewport `390x844`.
- Comparación final: inspección directa con `view_image` de conceptos y capturas renderizadas.

## Fidelity ledger

| Punto | Evidencia del concepto | Evidencia renderizada | Resultado |
|---|---|---|---|
| Navegación | Header blanco, marca a la izquierda, navegación centrada y cuenta a la derecha | Misma composición, orden y estado activo azul | Coincide |
| Estructura de Inicio | Perfil/amigos, feed central, solicitudes/notificaciones/cumpleaños a la derecha | Misma grilla de tres columnas y prioridad visual | Coincide |
| Sistema visual | Blanco y gris frío, azul cobalto, texto azul marino, bordes sutiles, radios pequeños | Tokens compartidos en `app.css`, sin gradientes ni glassmorphism | Coincide |
| Tipografía y controles | Jerarquía compacta, controles legibles y botones azules | Escalas, pesos, alturas y estados de foco consistentes | Coincide |
| Álbumes | Creación lateral, lista, detalle, fotos, comentarios y edición | Mismo patrón list/detail; agrega selección funcional de grupos requerida | Coincide con extensión funcional |
| Responsive | Menú móvil compacto, feed prioritario y controles táctiles | `390x844`, sin overflow en Inicio, Álbumes, Grupos, Perfil, Notificaciones ni Administración | Coincide |
| Interacciones | Publicar, solicitudes, edición, álbumes y grupos | Estado real persistido; no hay controles decorativos inertes | Verificado |

## Diferencias intencionales

- No se implementaron “Me gusta”, compartir, publicaciones de código, archivos adjuntos ni presencia en línea porque no aparecen en el relevamiento inicial ni en los casos de uso.
- Los avatares usan iniciales para no depender de imágenes personales inexistentes.
- Los grupos se gestionan en su propia pantalla en lugar de una tercera columna permanente dentro de Álbumes; conserva la navegación aprobada y evita saturación.
- La densidad del feed depende de los datos reales; no se agregaron métricas o publicaciones ficticias al producto.

## Diff de copy sobre el primer viewport

Se preservaron `UMBook`, `Inicio`, `Buscar`, `Álbumes`, `Grupos`, `Notificaciones`, `Cerrar sesión`, el compositor, actividad, solicitudes, notificaciones y cumpleaños. Se agregó `Personas que quizá conozcas` porque el relevamiento inicial lo exige. No quedaron textos decorativos o de marketing no aprobados.

## Resultado

La implementación fue verificada fielmente contra el sistema visual aceptado. No quedan desajustes materiales corregibles ni overflow móvil. Las diferencias restantes son deliberadas y responden al alcance funcional documentado.
