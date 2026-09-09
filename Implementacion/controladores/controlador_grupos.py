from flask import Blueprint, flash, redirect, render_template, request, session, url_for


controlador_grupos = Blueprint("grupos", __name__)


class ControladorGrupos:
    def listarGrupos(self):
        if "usuario_id" not in session:
            return redirect(url_for("registro.login"))
        from app import servicio_amistades, servicio_grupos
        uid = session["usuario_id"]
        return render_template(
            "grupos.html", grupos=servicio_grupos.obtenerGruposDeUsuario(uid),
            amigos=servicio_amistades.obtenerAmigos(uid),
        )

    def crearGrupo(self):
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

    def agregarAmigo(self, grupo_id: int):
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

    def gestionarGrupo(self, grupo_id: int):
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

    def eliminarAmigo(self, grupo_id: int, usuario_id: int):
        if "usuario_id" not in session:
            return redirect(url_for("registro.login"))
        from app import servicio_grupos
        ok = servicio_grupos.eliminarAmigo(grupo_id, usuario_id, session["usuario_id"])
        flash("Miembro eliminado." if ok else "No se pudo eliminar el miembro.",
              "success" if ok else "error")
        return redirect(url_for("grupos.listarGrupos"))

    def eliminarGrupo(self, grupo_id: int):
        if "usuario_id" not in session:
            return redirect(url_for("registro.login"))
        from app import servicio_grupos
        ok = servicio_grupos.eliminarGrupo(grupo_id, session["usuario_id"])
        flash("Grupo eliminado." if ok else "No tenés permiso para eliminarlo.",
              "success" if ok else "error")
        return redirect(url_for("grupos.listarGrupos"))


_controlador = ControladorGrupos()
controlador_grupos.add_url_rule("/grupos", endpoint="listarGrupos", view_func=_controlador.listarGrupos)
controlador_grupos.add_url_rule("/grupos/crear", endpoint="crearGrupo", view_func=_controlador.crearGrupo, methods=["POST"])
controlador_grupos.add_url_rule("/grupos/<int:grupo_id>/agregar", endpoint="agregarAmigo", view_func=_controlador.agregarAmigo, methods=["POST"])
controlador_grupos.add_url_rule("/grupos/<int:grupo_id>/editar", endpoint="gestionarGrupo", view_func=_controlador.gestionarGrupo, methods=["POST"])
controlador_grupos.add_url_rule("/grupos/<int:grupo_id>/miembros/<int:usuario_id>/eliminar", endpoint="eliminarAmigo", view_func=_controlador.eliminarAmigo, methods=["POST"])
controlador_grupos.add_url_rule("/grupos/<int:grupo_id>/eliminar", endpoint="eliminarGrupo", view_func=_controlador.eliminarGrupo, methods=["POST"])
