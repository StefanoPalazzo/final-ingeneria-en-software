import re

from flask import Blueprint, flash, redirect, render_template, request, session, url_for


controlador_registro = Blueprint("registro", __name__)


class ControladorRegistro:
    def _requiereSesion(self):
        return "usuario_id" in session

    def registro(self):
        from app import servicio_usuarios
        if request.method == "POST":
            datos = {
                "nombre": request.form.get("nombre", "").strip(),
                "apellido": request.form.get("apellido", "").strip(),
                "email": request.form.get("email", "").strip(),
                "usuario": request.form.get("usuario", "").strip(),
                "contraseña": request.form.get("contraseña", ""),
            }
            confirmacion = request.form.get("confirmar_contraseña", datos["contraseña"])
            if not all(datos.values()):
                flash("Todos los campos son obligatorios.", "error")
                return render_template("registro.html", datos=datos)
            if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", datos["email"]):
                flash("Ingresá una dirección de email válida.", "error")
                return render_template("registro.html", datos=datos)
            if len(datos["contraseña"]) < 6 or not re.search(r"[A-Z]", datos["contraseña"]) \
                    or not re.search(r"\d", datos["contraseña"]):
                flash("La contraseña debe tener 6 caracteres, una mayúscula y un número.", "error")
                return render_template("registro.html", datos=datos)
            if datos["contraseña"] != confirmacion:
                flash("Las contraseñas no coinciden.", "error")
                return render_template("registro.html", datos=datos)
            nuevo = servicio_usuarios.registrar(**datos)
            if nuevo is None:
                flash("El email o nombre de usuario ya está registrado.", "error")
                return render_template("registro.html", datos=datos)
            flash("Usuario registrado correctamente. Iniciá sesión.", "success")
            return redirect(url_for("registro.login"))
        return render_template("registro.html")

    def login(self):
        from app import servicio_usuarios
        if request.method == "POST":
            usuario = request.form.get("usuario", "").strip()
            contraseña = request.form.get("contraseña", "")
            user = servicio_usuarios.iniciarSesion(usuario, contraseña)
            if user:
                session.clear()
                session["usuario_id"] = user["id"]
                session["usuario"] = user["usuario"]
                session["es_admin"] = bool(user.get("es_admin"))
                session.permanent = True
                return redirect(url_for("registro.home"))
            flash("Credenciales inválidas o cuenta temporalmente deshabilitada.", "error")
        return render_template("login.html")

    def logout(self):
        session.clear()
        return redirect(url_for("registro.login"))

    def home(self):
        if not self._requiereSesion():
            return redirect(url_for("registro.login"))
        from app import db, servicio_amistades, servicio_usuarios
        uid = session["usuario_id"]
        servicio_usuarios.avisarCumpleaños()
        user = servicio_usuarios.obtenerPorId(uid)
        amigos = servicio_amistades.obtenerAmigos(uid)
        solicitudes = servicio_amistades.obtenerSolicitudesPendientes(uid)
        publicaciones = servicio_usuarios.obtenerFeed(uid)
        notificaciones = db.consultar(
            "SELECT * FROM notificaciones WHERE usuario_id=? ORDER BY fecha DESC LIMIT 6", (uid,)
        )
        no_leidas = db.consultar_uno(
            "SELECT COUNT(*) AS total FROM notificaciones WHERE usuario_id=? AND leida=0", (uid,)
        )["total"]
        cumpleanos = servicio_usuarios.obtenerCumpleanosProximos(uid)
        sugerencias = servicio_usuarios.obtenerSugerencias(uid)
        return render_template(
            "home.html", user=user, amigos=amigos, solicitudes=solicitudes,
            publicaciones=publicaciones, notificaciones=notificaciones,
            no_leidas=no_leidas, cumpleanos=cumpleanos, sugerencias=sugerencias,
        )

    def publicar(self):
        if not self._requiereSesion():
            return redirect(url_for("registro.login"))
        from app import servicio_usuarios
        uid = session["usuario_id"]
        propietario_id = request.form.get("propietario_id", type=int) or uid
        contenido = request.form.get("contenido", "").strip()
        if not contenido:
            flash("Escribí algo antes de publicar.", "error")
        elif len(contenido) > 1000:
            flash("La publicación no puede superar 1000 caracteres.", "error")
        else:
            publicacion = servicio_usuarios.publicarEnMuro(uid, propietario_id, contenido)
            flash("Comentario publicado." if publicacion else "No tenés permiso para escribir en ese muro.",
                  "success" if publicacion else "error")
        volver = request.form.get("volver")
        return redirect(volver or url_for("registro.home"))

    def actualizarPerfil(self):
        if not self._requiereSesion():
            return redirect(url_for("registro.login"))
        from app import servicio_grupos, servicio_usuarios
        uid = session["usuario_id"]
        if request.method == "POST":
            ok = servicio_usuarios.actualizarPerfil(
                uid,
                nombre=request.form.get("nombre", "").strip(),
                apellido=request.form.get("apellido", "").strip(),
                email=request.form.get("email", "").strip(),
                descripcion=request.form.get("descripcion", "").strip()[:240],
                privacidad_perfil=request.form.get("privacidad_perfil", "publico"),
                fecha_nacimiento=request.form.get("fecha_nacimiento") or None,
            )
            flash("Perfil actualizado." if ok else "No se pudo actualizar el perfil.",
                  "success" if ok else "error")
            return redirect(url_for("registro.actualizarPerfil"))
        return render_template(
            "perfil.html", user=servicio_usuarios.obtenerPorId(uid),
            muro=servicio_usuarios.obtenerMuro(uid, uid),
            grupos=servicio_grupos.obtenerGruposPropios(uid),
        )

    def verPerfil(self, usuario_id: int):
        if not self._requiereSesion():
            return redirect(url_for("registro.login"))
        from app import servicio_album, servicio_amistades, servicio_usuarios
        visitante_id = session["usuario_id"]
        user = servicio_usuarios.obtenerPorId(usuario_id)
        muro = servicio_usuarios.obtenerMuro(usuario_id, visitante_id)
        if not user or not muro:
            flash("El perfil no existe o es privado.", "error")
            return redirect(url_for("registro.home"))
        es_amigo = any(a["id"] == usuario_id for a in servicio_amistades.obtenerAmigos(visitante_id))
        return render_template(
            "perfil_publico.html", user=user, muro=muro, es_amigo=es_amigo,
            albumes=servicio_album.obtenerAlbumesVisibles(usuario_id, visitante_id),
        )

    def definirPermisosMuro(self):
        if not self._requiereSesion():
            return redirect(url_for("registro.login"))
        from app import servicio_usuarios
        grupos = [int(valor) for valor in request.form.getlist("grupos") if valor.isdigit()]
        ok = servicio_usuarios.definirPermisosMuro(
            session["usuario_id"], request.form.get("permiso", "publico"), grupos
        )
        flash("Permisos del muro actualizados." if ok else "No se pudieron actualizar los permisos.",
              "success" if ok else "error")
        return redirect(url_for("registro.actualizarPerfil"))

    def modificarComentarioMuro(self, publicacion_id: int):
        if not self._requiereSesion():
            return redirect(url_for("registro.login"))
        from app import servicio_usuarios
        ok = servicio_usuarios.modificarPublicacion(
            publicacion_id, session["usuario_id"], request.form.get("contenido", "").strip()
        )
        flash("Comentario actualizado." if ok else "No se pudo actualizar el comentario.",
              "success" if ok else "error")
        return redirect(request.form.get("volver") or url_for("registro.home"))

    def eliminarComentarioMuro(self, publicacion_id: int):
        if not self._requiereSesion():
            return redirect(url_for("registro.login"))
        from app import servicio_usuarios
        ok = servicio_usuarios.eliminarPublicacion(publicacion_id, session["usuario_id"])
        flash("Comentario eliminado." if ok else "No tenés permiso para eliminarlo.",
              "success" if ok else "error")
        return redirect(request.form.get("volver") or url_for("registro.home"))

    def configurarCumple(self):
        if not self._requiereSesion():
            return redirect(url_for("registro.login"))
        from app import servicio_usuarios
        try:
            dias = int(request.form.get("dias_recordatorio_cumple", 0))
        except ValueError:
            dias = -1
        ok = servicio_usuarios.configurarCumple(
            session["usuario_id"], request.form.get("fecha_nacimiento", ""), dias
        )
        flash("Recordatorio configurado." if ok else "Elegí entre 0 y 30 días.",
              "success" if ok else "error")
        return redirect(url_for("registro.actualizarPerfil"))

    def listarNotificaciones(self):
        if not self._requiereSesion():
            return redirect(url_for("registro.login"))
        from app import db
        uid = session["usuario_id"]
        notificaciones = db.consultar(
            "SELECT * FROM notificaciones WHERE usuario_id=? ORDER BY fecha DESC", (uid,)
        )
        db.ejecutar("UPDATE notificaciones SET leida=1 WHERE usuario_id=?", (uid,))
        return render_template("notificaciones.html", notificaciones=notificaciones)


_controlador = ControladorRegistro()
controlador_registro.add_url_rule("/registro", endpoint="registro", view_func=_controlador.registro, methods=["GET", "POST"])
controlador_registro.add_url_rule("/login", endpoint="login", view_func=_controlador.login, methods=["GET", "POST"])
controlador_registro.add_url_rule("/logout", endpoint="logout", view_func=_controlador.logout, methods=["POST"])
controlador_registro.add_url_rule("/", endpoint="home", view_func=_controlador.home)
controlador_registro.add_url_rule("/publicar", endpoint="publicar", view_func=_controlador.publicar, methods=["POST"])
controlador_registro.add_url_rule("/perfil", endpoint="actualizarPerfil", view_func=_controlador.actualizarPerfil, methods=["GET", "POST"])
controlador_registro.add_url_rule("/usuarios/<int:usuario_id>", endpoint="verPerfil", view_func=_controlador.verPerfil)
controlador_registro.add_url_rule("/perfil/muro/permisos", endpoint="definirPermisosMuro", view_func=_controlador.definirPermisosMuro, methods=["POST"])
controlador_registro.add_url_rule("/muro/comentarios/<int:publicacion_id>/editar", endpoint="modificarComentarioMuro", view_func=_controlador.modificarComentarioMuro, methods=["POST"])
controlador_registro.add_url_rule("/muro/comentarios/<int:publicacion_id>/eliminar", endpoint="eliminarComentarioMuro", view_func=_controlador.eliminarComentarioMuro, methods=["POST"])
controlador_registro.add_url_rule("/perfil/cumpleanos", endpoint="configurarCumple", view_func=_controlador.configurarCumple, methods=["POST"])
controlador_registro.add_url_rule("/notificaciones", endpoint="listarNotificaciones", view_func=_controlador.listarNotificaciones)
