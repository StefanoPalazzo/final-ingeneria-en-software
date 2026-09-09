import os
from io import BytesIO
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

ARCHIVO_DB = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
ARCHIVO_DB.close()
os.environ["UMBOOK_DB"] = ARCHIVO_DB.name
os.environ["UMBOOK_SECRET_KEY"] = "test-secret"

from app import (app, db, servicio_album, servicio_amistades, servicio_grupos,
                 servicio_usuarios)


class UMBookTestCase(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        for suffix in ("", "-wal", "-shm"):
            Path(ARCHIVO_DB.name + suffix).unlink(missing_ok=True)

    def setUp(self):
        app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
        self.cliente = app.test_client()
        for tabla in (
            "emails_cumpleanos", "notificaciones", "comentarios",
            "album_grupos_visual", "album_grupos_comentario", "fotos", "albumes",
            "muro_grupos_comentario", "grupo_miembros", "grupos", "amistades",
            "solicitudes_amistad", "publicaciones_muro",
            "muros", "usuarios",
        ):
            db.ejecutar(f"DELETE FROM {tabla}")
        self.ana = servicio_usuarios.registrar(
            "Ana", "Pérez", "ana@example.com", "ana", "Clave1"
        )
        self.bruno = servicio_usuarios.registrar(
            "Bruno", "Díaz", "bruno@example.com", "bruno", "Clave2"
        )
        self.carla = servicio_usuarios.registrar(
            "Carla", "Sosa", "carla@example.com", "carla", "Clave3"
        )

    def iniciar_sesion(self, usuario="ana", contraseña="Clave1"):
        return self.cliente.post(
            "/login", data={"usuario": usuario, "contraseña": contraseña},
            follow_redirects=True,
        )

    def test_registro_valida_duplicados_y_contrasena(self):
        respuesta = self.cliente.post("/registro", data={
            "nombre": "Ada", "apellido": "Lovelace", "email": "ada@example.com",
            "usuario": "ada", "contraseña": "debil", "confirmar_contraseña": "debil",
        })
        self.assertIn("mayúscula".encode(), respuesta.data)
        respuesta = self.cliente.post("/registro", data={
            "nombre": "Ada", "apellido": "Lovelace", "email": "ana@example.com",
            "usuario": "ada", "contraseña": "Segura1", "confirmar_contraseña": "Segura1",
        })
        self.assertIn("ya está registrado".encode(), respuesta.data)

    def test_login_y_sesion_protegida(self):
        respuesta = self.iniciar_sesion()
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn(b"Actividad reciente", respuesta.data)
        self.cliente.post("/logout")
        respuesta = self.cliente.get("/albumes")
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn("/login", respuesta.location)

    def test_solicitud_solo_destinatario_puede_responder(self):
        self.assertTrue(servicio_amistades.enviarSolicitud(self.ana["id"], self.bruno["id"]))
        solicitud = db.consultar_uno("SELECT * FROM solicitudes_amistad")
        self.iniciar_sesion("carla", "Clave3")
        respuesta = self.cliente.post(
            f"/solicitud/responder/{solicitud['id']}", data={"accion": "aceptar"},
            follow_redirects=True,
        )
        self.assertIn("no te pertenece".encode(), respuesta.data)
        self.assertFalse(servicio_amistades.obtenerAmigos(self.ana["id"]))
        self.cliente.post("/logout")
        self.iniciar_sesion("bruno", "Clave2")
        self.cliente.post(f"/solicitud/responder/{solicitud['id']}", data={"accion": "aceptar"})
        self.assertEqual(len(servicio_amistades.obtenerAmigos(self.ana["id"])), 1)

    def test_token_email_persiste_y_se_usa_una_vez(self):
        servicio_amistades.enviarSolicitud(self.ana["id"], self.bruno["id"])
        solicitud = db.consultar_uno("SELECT * FROM solicitudes_amistad")
        self.assertTrue(servicio_amistades.responderSolicitudPorToken(solicitud["token"], True))
        self.assertFalse(servicio_amistades.responderSolicitudPorToken(solicitud["token"], True))

    def test_subir_foto_ajena_no_deja_archivo_local(self):
        album = servicio_album.crearAlbum("Solo Ana", self.ana["id"])
        with tempfile.TemporaryDirectory() as directorio:
            anterior = app.config["UPLOAD_FOLDER"]
            app.config["UPLOAD_FOLDER"] = directorio
            try:
                self.iniciar_sesion("bruno", "Clave2")
                respuesta = self.cliente.post(
                    f"/albumes/{album['id']}/foto",
                    data={"foto": (BytesIO(b"imagen de prueba"), "intento.png")},
                    content_type="multipart/form-data", follow_redirects=True,
                )
            finally:
                app.config["UPLOAD_FOLDER"] = anterior
            self.assertIn("No tenés permiso".encode(), respuesta.data)
            self.assertEqual(list(Path(directorio).iterdir()), [])
        self.assertEqual(db.consultar_uno("SELECT COUNT(*) AS total FROM fotos")["total"], 0)

    def test_album_impide_edicion_ajena_y_modera_ofensas(self):
        album = servicio_album.crearAlbum("Viaje", self.ana["id"])
        self.assertFalse(servicio_album.actualizarAlbum(
            album["id"], self.bruno["id"], nombre="Robado"
        ))
        foto = servicio_album.agregarFoto(album["id"], "https://example.com/a.jpg", self.ana["id"])
        self.assertIsNone(servicio_album.agregarComentario(
            foto["id"], "Sos un idiota", self.bruno["id"]
        ))
        self.assertIsNotNone(servicio_album.agregarComentario(
            foto["id"], "Excelente foto", self.bruno["id"]
        ))

    def test_grupo_solo_admite_amigos_y_propietario(self):
        grupo = servicio_grupos.crearGrupo("Facu", self.ana["id"])
        self.assertFalse(servicio_grupos.agregarAmigo(
            grupo["id"], self.bruno["id"], self.ana["id"]
        ))
        servicio_amistades.enviarSolicitud(self.ana["id"], self.bruno["id"])
        solicitud = db.consultar_uno("SELECT id FROM solicitudes_amistad")
        servicio_amistades.responderSolicitud(solicitud["id"], True, self.bruno["id"])
        self.assertTrue(servicio_grupos.agregarAmigo(
            grupo["id"], self.bruno["id"], self.ana["id"]
        ))
        self.assertFalse(servicio_grupos.actualizarGrupo(
            grupo["id"], self.bruno["id"], nombre="Ajeno"
        ))

    def test_configurar_cumpleanos_valida_rango(self):
        self.assertFalse(servicio_usuarios.configurarCumple(
            self.ana["id"], "2000-06-22", 31
        ))
        self.assertTrue(servicio_usuarios.configurarCumple(
            self.ana["id"], "2000-06-22", 7
        ))

    def test_permisos_album_por_grupos_controlan_vista_y_comentarios(self):
        self._hacer_amigos(self.ana, self.bruno)
        grupo = servicio_grupos.crearGrupo("Cercanos", self.ana["id"])
        self.assertTrue(servicio_grupos.agregarAmigo(
            grupo["id"], self.bruno["id"], self.ana["id"]
        ))
        album = servicio_album.crearAlbum(
            "Privado", self.ana["id"], "grupos", "grupos"
        )
        servicio_album.definirPermisos(
            album["id"], "grupos", "grupos", self.ana["id"],
            [grupo["id"]], [grupo["id"]],
        )
        foto = servicio_album.agregarFoto(
            album["id"], "/media/fotos/grupo.jpg", self.ana["id"]
        )
        self.assertIsNotNone(servicio_album.obtenerAlbum(album["id"], self.bruno["id"]))
        self.assertIsNone(servicio_album.obtenerAlbum(album["id"], self.carla["id"]))
        self.assertTrue(servicio_album.puedeVerFoto("grupo.jpg", self.bruno["id"]))
        self.assertFalse(servicio_album.puedeVerFoto("grupo.jpg", self.carla["id"]))
        self.assertIsNotNone(servicio_album.agregarComentario(
            foto["id"], "Foto compartida", self.bruno["id"]
        ))
        self.assertIsNone(servicio_album.agregarComentario(
            foto["id"], "No autorizada", self.carla["id"]
        ))
        self.assertTrue(servicio_amistades.eliminarAmistad(
            self.ana["id"], self.bruno["id"]
        ))
        self.assertIsNone(servicio_album.obtenerAlbum(album["id"], self.bruno["id"]))

    def test_usuario_modifica_y_propietario_elimina_comentario(self):
        album = servicio_album.crearAlbum("Público", self.ana["id"])
        foto = servicio_album.agregarFoto(
            album["id"], "https://example.com/a.jpg", self.ana["id"]
        )
        comentario = servicio_album.agregarComentario(
            foto["id"], "Primera versión", self.bruno["id"]
        )
        self.assertFalse(servicio_album.modificarComentario(
            comentario["id"], self.carla["id"], "Ajeno"
        ))
        self.assertTrue(servicio_album.modificarComentario(
            comentario["id"], self.bruno["id"], "Versión corregida"
        ))
        self.assertTrue(servicio_album.eliminarComentario(
            comentario["id"], self.ana["id"], "Eliminado por el propietario"
        ))
        visible = servicio_album.obtenerFotosDeAlbum(album["id"])[0]["comentarios"][0]
        self.assertEqual(visible["contenido"], "Versión corregida")
        self.assertEqual(visible["eliminado"], 1)

    def test_muro_respeta_grupos_y_permita_editar_eliminar(self):
        self._hacer_amigos(self.ana, self.bruno)
        self._hacer_amigos(self.ana, self.carla)
        grupo = servicio_grupos.crearGrupo("Muro", self.ana["id"])
        servicio_grupos.agregarAmigo(grupo["id"], self.bruno["id"], self.ana["id"])
        servicio_usuarios.definirPermisosMuro(self.ana["id"], "grupos", [grupo["id"]])
        publicacion = servicio_usuarios.publicarEnMuro(
            self.bruno["id"], self.ana["id"], "Hola Ana"
        )
        self.assertIsNotNone(publicacion)
        self.assertIsNone(servicio_usuarios.publicarEnMuro(
            self.carla["id"], self.ana["id"], "Sin permiso"
        ))
        self.assertTrue(servicio_usuarios.modificarPublicacion(
            publicacion["id"], self.bruno["id"], "Hola Ana, editado"
        ))
        self.assertTrue(servicio_usuarios.eliminarPublicacion(
            publicacion["id"], self.ana["id"], "Eliminado por la dueña del muro"
        ))
        muro = servicio_usuarios.obtenerMuro(self.ana["id"], self.bruno["id"])
        self.assertEqual(muro["publicaciones"][0]["eliminado"], 1)

    def test_sugerencias_requieren_mas_de_dos_amigos_en_comun(self):
        comunes = []
        for indice in range(3):
            comun = servicio_usuarios.registrar(
                f"Común{indice}", "Test", f"comun{indice}@example.com",
                f"comun{indice}", "Clave9"
            )
            comunes.append(comun)
            self._hacer_amigos(self.ana, comun)
            self._hacer_amigos(self.carla, comun)
        sugerencias = servicio_usuarios.obtenerSugerencias(self.ana["id"])
        candidata = next(s for s in sugerencias if s["id"] == self.carla["id"])
        self.assertEqual(candidata["amigos_en_comun"], 3)

    def test_cumpleanos_usan_configuracion_del_usuario_y_email_diario(self):
        self._hacer_amigos(self.ana, self.bruno)
        self._hacer_amigos(self.ana, self.carla)
        manana = date.today() + timedelta(days=1)
        cinco_dias = date.today() + timedelta(days=5)
        servicio_usuarios.configurarCumple(self.ana["id"], "2000-01-01", 3)
        servicio_usuarios.configurarCumple(
            self.bruno["id"], manana.isoformat(), 0
        )
        servicio_usuarios.configurarCumple(
            self.carla["id"], cinco_dias.isoformat(), 0
        )
        proximos = servicio_usuarios.obtenerCumpleanosProximos(self.ana["id"])
        self.assertEqual([p["id"] for p in proximos], [self.bruno["id"]])
        self.assertEqual(servicio_usuarios.avisarCumpleaños(), 1)
        self.assertEqual(servicio_usuarios.avisarCumpleaños(), 0)

    def test_actualizar_perfil_notifica_a_amigos(self):
        self._hacer_amigos(self.ana, self.bruno)
        self.assertTrue(servicio_usuarios.actualizarPerfil(
            self.ana["id"], descripcion="Nueva descripción"
        ))
        notificacion = db.consultar_uno(
            "SELECT * FROM notificaciones WHERE usuario_id=? AND tipo='perfil'",
            (self.bruno["id"],),
        )
        self.assertIn("actualizó su perfil", notificacion["mensaje"])

    def test_paginas_principales_renderizan_con_los_nuevos_flujos(self):
        self._hacer_amigos(self.ana, self.bruno)
        album = servicio_album.crearAlbum("Visible", self.bruno["id"])
        db.ejecutar("UPDATE usuarios SET es_admin=1 WHERE id=?", (self.ana["id"],))
        self.iniciar_sesion()
        for ruta in (
            "/", "/buscar?q=Bruno", "/albumes", "/grupos", "/perfil",
            f"/usuarios/{self.bruno['id']}", f"/albumes/ver/{album['id']}",
            "/notificaciones", "/admin",
        ):
            with self.subTest(ruta=ruta):
                respuesta = self.cliente.get(ruta)
                self.assertEqual(respuesta.status_code, 200)


    def test_admin_muestra_comentarios_recientes(self):
        self._hacer_amigos(self.ana, self.bruno)
        db.ejecutar("UPDATE usuarios SET es_admin=1 WHERE id=?", (self.ana["id"],))
        publicacion = servicio_usuarios.publicarEnMuro(
            self.bruno["id"], self.ana["id"], "Comentario reciente de muro"
        )
        album = servicio_album.crearAlbum("Moderable", self.ana["id"])
        foto = servicio_album.agregarFoto(
            album["id"], "https://example.com/foto.jpg", self.ana["id"]
        )
        comentario = servicio_album.agregarComentario(
            foto["id"], "Comentario reciente de álbum", self.bruno["id"]
        )
        self.assertIsNotNone(publicacion)
        self.assertIsNotNone(comentario)

        self.iniciar_sesion()
        respuesta = self.cliente.get("/admin")

        self.assertEqual(respuesta.status_code, 200)
        self.assertIn("Comentario reciente de muro".encode(), respuesta.data)
        self.assertIn("Comentario reciente de álbum".encode(), respuesta.data)

    def test_admin_modera_comentario_y_rechaza_motivo_invalido(self):
        db.ejecutar("UPDATE usuarios SET es_admin=1 WHERE id=?", (self.ana["id"],))
        self._hacer_amigos(self.ana, self.bruno)
        album = servicio_album.crearAlbum("Moderable", self.ana["id"])
        foto = servicio_album.agregarFoto(
            album["id"], "https://example.com/foto.jpg", self.ana["id"]
        )
        comentario = servicio_album.agregarComentario(
            foto["id"], "Comentario original", self.bruno["id"]
        )
        publicacion = servicio_usuarios.publicarEnMuro(
            self.bruno["id"], self.ana["id"], "Comentario original de muro"
        )
        self.assertIsNotNone(publicacion)
        self.iniciar_sesion()

        respuesta = self.cliente.post(
            f"/admin/comentarios/{comentario['id']}/eliminar",
            data={"motivo": "corto"},
            follow_redirects=True,
        )
        sin_modificar = db.consultar_uno(
            "SELECT contenido,eliminado,motivo_eliminacion FROM comentarios WHERE id=?",
            (comentario["id"],),
        )
        self.assertIn("al menos 6 caracteres".encode(), respuesta.data)
        self.assertEqual(sin_modificar["eliminado"], 0)
        self.assertIsNone(sin_modificar["motivo_eliminacion"])

        motivo = "Contenido inapropiado"
        respuesta = self.cliente.post(
            f"/admin/comentarios/{comentario['id']}/eliminar",
            data={"motivo": motivo},
            follow_redirects=True,
        )
        moderado = db.consultar_uno(
            "SELECT contenido,eliminado,motivo_eliminacion FROM comentarios WHERE id=?",
            (comentario["id"],),
        )
        self.assertIn("Comentario eliminado por el administrador".encode(), respuesta.data)
        self.assertEqual(moderado["contenido"], "Comentario original")
        self.assertEqual(moderado["eliminado"], 1)
        self.assertEqual(moderado["motivo_eliminacion"], motivo)

        album_renderizado = self.cliente.get(f"/albumes?album_id={album['id']}")
        self.assertIn(f"Comentario eliminado: {motivo}".encode(), album_renderizado.data)

        respuesta = self.cliente.post(
            f"/admin/muro/{publicacion['id']}/eliminar",
            data={"motivo": "corto"},
            follow_redirects=True,
        )
        muro_sin_modificar = db.consultar_uno(
            "SELECT contenido,eliminado,motivo_eliminacion "
            "FROM publicaciones_muro WHERE id=?",
            (publicacion["id"],),
        )
        self.assertIn("al menos 6 caracteres".encode(), respuesta.data)
        self.assertEqual(muro_sin_modificar["eliminado"], 0)
        self.assertIsNone(muro_sin_modificar["motivo_eliminacion"])

        motivo_muro = "Motivo"
        self.cliente.post(
            f"/admin/muro/{publicacion['id']}/eliminar",
            data={"motivo": motivo_muro},
            follow_redirects=True,
        )
        muro_moderado = db.consultar_uno(
            "SELECT contenido,eliminado,motivo_eliminacion "
            "FROM publicaciones_muro WHERE id=?",
            (publicacion["id"],),
        )
        self.assertEqual(muro_moderado["contenido"], "Comentario original de muro")
        self.assertEqual(muro_moderado["eliminado"], 1)
        self.assertEqual(muro_moderado["motivo_eliminacion"], motivo_muro)

        muro_renderizado = self.cliente.get("/")
        self.assertIn(
            f"Comentario eliminado: {motivo_muro}".encode(), muro_renderizado.data
        )

    def _hacer_amigos(self, usuario_a, usuario_b):
        servicio_amistades.enviarSolicitud(usuario_a["id"], usuario_b["id"])
        solicitud = db.consultar_uno(
            "SELECT id FROM solicitudes_amistad WHERE remitente_id=? "
            "AND destinatario_id=? AND estado='pendiente'",
            (usuario_a["id"], usuario_b["id"]),
        )
        servicio_amistades.responderSolicitud(
            solicitud["id"], True, usuario_b["id"]
        )


if __name__ == "__main__":
    unittest.main()
