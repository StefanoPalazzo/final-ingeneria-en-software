from flask import Blueprint, render_template, request, redirect, url_for, session, flash

controlador_grupos = Blueprint("grupos", __name__)


@controlador_grupos.route("/grupos")
def listarGrupos():
    if "usuario_id" not in session:
        return redirect(url_for("registro.login"))
    from app import servicio_grupos
    uid = session["usuario_id"]
    grupos = servicio_grupos.obtenerGruposDeUsuario(uid)
    return render_template("grupos.html", grupos=grupos)


@controlador_grupos.route("/grupos/crear", methods=["POST"])
def crearGrupo():
    if "usuario_id" not in session:
        return redirect(url_for("registro.login"))
    from app import servicio_grupos
    nombre = request.form.get("nombre", "").strip()
    if nombre:
        servicio_grupos.crearGrupo(nombre, session["usuario_id"])
        flash(f"Grupo '{nombre}' creado.", "success")
    return redirect(url_for("grupos.listarGrupos"))


@controlador_grupos.route("/grupos/<int:grupo_id>/agregar", methods=["POST"])
def agregarAmigo(grupo_id: int):
    if "usuario_id" not in session:
        return redirect(url_for("registro.login"))
    from app import servicio_grupos, db
    grupo = db.consultar_uno("SELECT propietario_id FROM grupos WHERE id=?", (grupo_id,))
    if not grupo or grupo["propietario_id"] != session["usuario_id"]:
        flash("Solo el propietario puede agregar miembros.", "error")
        return redirect(url_for("grupos.listarGrupos"))
    usuario_id = int(request.form.get("usuario_id", 0))
    ok = servicio_grupos.agregarAmigo(grupo_id, usuario_id)
    flash("Amigo agregado al grupo." if ok else "Ya es miembro.", "info")
    return redirect(url_for("grupos.listarGrupos"))
