from flask import Blueprint, flash, redirect, render_template, request, session, url_for


controlador_grupos = Blueprint("grupos", __name__)


@controlador_grupos.route("/grupos")
def listarGrupos():
    if "usuario_id" not in session:
        return redirect(url_for("registro.login"))
    from app import servicio_amistades, servicio_grupos
    uid = session["usuario_id"]
    return render_template(
        "grupos.html", grupos=servicio_grupos.obtenerGruposDeUsuario(uid),
        amigos=servicio_amistades.obtenerAmigos(uid),
    )


@controlador_grupos.route("/grupos/crear", methods=["POST"])
def crearGrupo():
    if "usuario_id" not in session:
        return redirect(url_for("registro.login"))
    from app import servicio_grupos
    nombre = request.form.get("nombre", "").strip()
    if not nombre:
        flash("El nombre del grupo es obligatorio.", "error")
        return redirect(url_for("grupos.listarGrupos"))
    grupo = servicio_grupos.crearGrupo(
        nombre[:80], session["usuario_id"], request.form.get("descripcion", "").strip()[:300],
        request.form.get("permiso_visual", "privado"),
        request.form.get("permiso_comentario", "privado"),
    )
    for miembro_id in request.form.getlist("miembros")[:254]:
        servicio_grupos.agregarAmigo(grupo["id"], int(miembro_id), session["usuario_id"])
    flash(f"Grupo '{nombre}' creado.", "success")
    return redirect(url_for("grupos.listarGrupos"))


@controlador_grupos.route("/grupos/<int:grupo_id>/agregar", methods=["POST"])
def agregarAmigo(grupo_id: int):
    if "usuario_id" not in session:
        return redirect(url_for("registro.login"))
    from app import servicio_grupos
    usuario_id = request.form.get("usuario_id", type=int)
    ok = bool(usuario_id and servicio_grupos.agregarAmigo(
        grupo_id, usuario_id, session["usuario_id"]
    ))
    flash("Amigo agregado al grupo." if ok else "No se pudo agregar: revisá amistad, límite o permisos.",
          "success" if ok else "error")
    return redirect(url_for("grupos.listarGrupos"))


@controlador_grupos.route("/grupos/<int:grupo_id>/editar", methods=["POST"])
def gestionarGrupo(grupo_id: int):
    if "usuario_id" not in session:
        return redirect(url_for("registro.login"))
    from app import servicio_grupos
    ok = servicio_grupos.actualizarGrupo(
        grupo_id, session["usuario_id"], nombre=request.form.get("nombre", "").strip(),
        descripcion=request.form.get("descripcion", "").strip()[:300],
        permiso_visual=request.form.get("permiso_visual", "privado"),
        permiso_comentario=request.form.get("permiso_comentario", "privado"),
    )
    flash("Grupo actualizado." if ok else "No tenés permiso para editarlo.",
          "success" if ok else "error")
    return redirect(url_for("grupos.listarGrupos"))


@controlador_grupos.route("/grupos/<int:grupo_id>/miembros/<int:usuario_id>/eliminar", methods=["POST"])
def eliminarAmigo(grupo_id: int, usuario_id: int):
    if "usuario_id" not in session:
        return redirect(url_for("registro.login"))
    from app import servicio_grupos
    ok = servicio_grupos.eliminarAmigo(grupo_id, usuario_id, session["usuario_id"])
    flash("Miembro eliminado." if ok else "No se pudo eliminar el miembro.",
          "success" if ok else "error")
    return redirect(url_for("grupos.listarGrupos"))


@controlador_grupos.route("/grupos/<int:grupo_id>/eliminar", methods=["POST"])
def eliminarGrupo(grupo_id: int):
    if "usuario_id" not in session:
        return redirect(url_for("registro.login"))
    from app import servicio_grupos
    ok = servicio_grupos.eliminarGrupo(grupo_id, session["usuario_id"])
    flash("Grupo eliminado." if ok else "No tenés permiso para eliminarlo.",
          "success" if ok else "error")
    return redirect(url_for("grupos.listarGrupos"))
