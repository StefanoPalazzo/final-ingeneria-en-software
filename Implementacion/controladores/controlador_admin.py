from flask import Blueprint, flash, redirect, render_template, request, session, url_for


controlador_admin = Blueprint("admin", __name__, url_prefix="/admin")


def _esAdministrador() -> bool:
    return bool(session.get("es_admin"))


@controlador_admin.route("")
def panelAdministrador():
    if not _esAdministrador():
        flash("Acceso exclusivo para administradores.", "error")
        return redirect(url_for("registro.home"))
    from app import db, servicio_usuarios
    comentarios = db.consultar(
        "SELECT c.id,c.contenido,c.fecha,u.usuario,f.titulo,'foto' AS tipo FROM comentarios c "
        "JOIN usuarios u ON u.id=c.usuario_id JOIN fotos f ON f.id=c.foto_id "
        "WHERE c.eliminado=0 UNION ALL "
        "SELECT pm.id,pm.contenido,pm.fecha,u.usuario,'Muro' AS titulo,'muro' AS tipo "
        "FROM publicaciones_muro pm JOIN usuarios u ON u.id=pm.autor_id "
        "WHERE pm.eliminado=0 ORDER BY fecha DESC LIMIT 100"
    )
    return render_template("admin.html", usuarios=servicio_usuarios.listarUsuarios(),
                           comentarios=comentarios)


@controlador_admin.route("/usuarios/<int:usuario_id>/deshabilitar", methods=["POST"])
def deshabilitarUsuario(usuario_id: int):
    if not _esAdministrador():
        return redirect(url_for("registro.home"))
    from app import servicio_usuarios
    servicio_usuarios.deshabilitar(usuario_id)
    flash("Usuario deshabilitado por 6 horas.", "success")
    return redirect(url_for("admin.panelAdministrador"))


@controlador_admin.route("/usuarios/<int:usuario_id>/reactivar", methods=["POST"])
def reactivarUsuario(usuario_id: int):
    if not _esAdministrador():
        return redirect(url_for("registro.home"))
    from app import servicio_usuarios
    servicio_usuarios.reactivar(usuario_id)
    flash("Usuario reactivado.", "success")
    return redirect(url_for("admin.panelAdministrador"))


@controlador_admin.route("/comentarios/<int:comentario_id>/eliminar", methods=["POST"])
def eliminarComentarios(comentario_id: int):
    if not _esAdministrador():
        return redirect(url_for("registro.home"))
    motivo = request.form.get("motivo", "").strip()
    if len(motivo) < 6:
        flash("El motivo debe tener al menos 6 caracteres.", "error")
    else:
        from app import db
        db.ejecutar(
            "UPDATE comentarios SET eliminado=1,motivo_eliminacion=? WHERE id=?",
            (motivo, comentario_id),
        )
        flash("Comentario eliminado.", "success")
    return redirect(url_for("admin.panelAdministrador"))


@controlador_admin.route("/muro/<int:publicacion_id>/eliminar", methods=["POST"])
def eliminarComentarioMuro(publicacion_id: int):
    if not _esAdministrador():
        return redirect(url_for("registro.home"))
    motivo = request.form.get("motivo", "").strip()
    if len(motivo) < 6:
        flash("El motivo debe tener al menos 6 caracteres.", "error")
    else:
        from app import db
        db.ejecutar(
            "UPDATE publicaciones_muro SET eliminado=1,motivo_eliminacion=? WHERE id=?",
            (motivo, publicacion_id),
        )
        flash("Comentario del muro eliminado.", "success")
    return redirect(url_for("admin.panelAdministrador"))
