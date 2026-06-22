from flask import Blueprint, render_template, request, redirect, url_for, session, flash

controlador_amistad = Blueprint("amistad", __name__)


@controlador_amistad.route("/buscar")
def buscar():
    if "usuario_id" not in session:
        return redirect(url_for("registro.login"))
    from app import servicio_usuarios
    q = request.args.get("q", "").strip()
    resultados = servicio_usuarios.buscarPorNombre(q) if q else []
    return render_template("buscar.html", resultados=resultados, q=q)


@controlador_amistad.route("/solicitud/enviar/<int:destinatario_id>", methods=["POST"])
def enviarSolicitud(destinatario_id: int):
    if "usuario_id" not in session:
        return redirect(url_for("registro.login"))
    from app import servicio_amistades
    ok = servicio_amistades.enviarSolicitud(session["usuario_id"], destinatario_id)
    flash("Solicitud enviada." if ok else "Ya existe una solicitud pendiente.", "info")
    return redirect(url_for("amistad.buscar"))


@controlador_amistad.route("/solicitud/responder/<int:solicitud_id>", methods=["POST"])
def responderSolicitud(solicitud_id: int):
    if "usuario_id" not in session:
        return redirect(url_for("registro.login"))
    from app import servicio_amistades
    aceptar = request.form.get("accion") == "aceptar"
    servicio_amistades.responderSolicitud(solicitud_id, aceptar)
    flash("Solicitud aceptada." if aceptar else "Solicitud rechazada.", "info")
    return redirect(url_for("registro.home"))
