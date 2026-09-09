from flask import Blueprint, flash, redirect, render_template, request, session, url_for


controlador_admin = Blueprint("admin", __name__, url_prefix="/admin")


class ControladorAdmin:
    def _esAdministrador(self) -> bool:
        return bool(session.get("es_admin"))

    def panelAdministrador(self):
        if not self._esAdministrador():
            flash("Acceso restringido a administradores.", "error")
            return redirect(url_for("registro.home"))
        from app import db, servicio_usuarios
        comentarios_album = db.consultar(
            "SELECT c.id,c.contenido,c.fecha,u.usuario,'album' AS tipo "
            "FROM comentarios c JOIN usuarios u ON u.id=c.usuario_id "
            "JOIN fotos f ON f.id=c.foto_id JOIN albumes a ON a.id=f.album_id "
            "WHERE c.eliminado=0 ORDER BY c.fecha DESC LIMIT 50"
        )
        comentarios_muro = db.consultar(
            "SELECT p.id,p.contenido,p.fecha,autor.usuario,'muro' AS tipo "
            "FROM publicaciones_muro p JOIN usuarios autor ON autor.id=p.autor_id "
            "JOIN muros m ON m.id=p.muro_id "
            "JOIN usuarios duenio ON duenio.id=m.usuario_id "
            "WHERE p.eliminado=0 ORDER BY p.fecha DESC LIMIT 50"
        )
        comentarios = sorted(
            [*comentarios_album, *comentarios_muro],
            key=lambda comentario: comentario["fecha"],
            reverse=True,
        )[:50]
        return render_template(
            "admin.html", usuarios=servicio_usuarios.listarUsuarios(),
            comentarios=comentarios,
        )

    def deshabilitarUsuario(self, usuario_id: int):
        if not self._esAdministrador():
            return redirect(url_for("registro.home"))
        from app import servicio_usuarios
        horas = request.form.get("horas", type=int) or 6
        servicio_usuarios.deshabilitar(usuario_id, horas)
        flash("Usuario deshabilitado temporalmente.", "warning")
        return redirect(url_for("admin.panelAdministrador"))

    def reactivarUsuario(self, usuario_id: int):
        if not self._esAdministrador():
            return redirect(url_for("registro.home"))
        from app import servicio_usuarios
        servicio_usuarios.reactivar(usuario_id)
        flash("Usuario reactivado.", "success")
        return redirect(url_for("admin.panelAdministrador"))

    def eliminarComentario(self, comentario_id: int):
        if not self._esAdministrador():
            return redirect(url_for("registro.home"))
        motivo = request.form.get("motivo", "").strip()
        if len(motivo) < 6:
            flash("El motivo debe tener al menos 6 caracteres.", "error")
            return redirect(url_for("admin.panelAdministrador"))
        from app import db
        db.ejecutar(
            "UPDATE comentarios SET motivo_eliminacion=?, eliminado=1 WHERE id=?",
            (motivo, comentario_id),
        )
        flash("Comentario eliminado por el administrador.", "success")
        return redirect(url_for("admin.panelAdministrador"))

    def eliminarComentarioMuro(self, publicacion_id: int):
        if not self._esAdministrador():
            return redirect(url_for("registro.home"))
        motivo = request.form.get("motivo", "").strip()
        if len(motivo) < 6:
            flash("El motivo debe tener al menos 6 caracteres.", "error")
            return redirect(url_for("admin.panelAdministrador"))
        from app import db
        db.ejecutar(
            "UPDATE publicaciones_muro SET motivo_eliminacion=?, eliminado=1 WHERE id=?",
            (motivo, publicacion_id),
        )
        flash("Comentario del muro eliminado por el administrador.", "success")
        return redirect(url_for("admin.panelAdministrador"))


_controlador = ControladorAdmin()
controlador_admin.add_url_rule("", endpoint="panelAdministrador", view_func=_controlador.panelAdministrador)
controlador_admin.add_url_rule("/usuarios/<int:usuario_id>/deshabilitar", endpoint="deshabilitarUsuario", view_func=_controlador.deshabilitarUsuario, methods=["POST"])
controlador_admin.add_url_rule("/usuarios/<int:usuario_id>/reactivar", endpoint="reactivarUsuario", view_func=_controlador.reactivarUsuario, methods=["POST"])
controlador_admin.add_url_rule("/comentarios/<int:comentario_id>/eliminar", endpoint="eliminarComentario", view_func=_controlador.eliminarComentario, methods=["POST"])
controlador_admin.add_url_rule("/muro/<int:publicacion_id>/eliminar", endpoint="eliminarComentarioMuro", view_func=_controlador.eliminarComentarioMuro, methods=["POST"])
