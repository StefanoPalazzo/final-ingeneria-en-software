from flask import Blueprint, render_template, request, redirect, url_for, session, flash

controlador_amistad = Blueprint("amistad", __name__)


@controlador_amistad.route("/buscar")
def buscar():
    if "usuario_id" not in session:
        return redirect(url_for("registro.login"))
    from app import servicio_usuarios, servicio_amistades, db
    uid = session["usuario_id"]
    q = request.args.get("q", "").strip()
    resultados = servicio_usuarios.buscarPorNombre(q) if q else []
    amigos_ids = {a["id"] for a in servicio_amistades.obtenerAmigos(uid)}
    pendientes_ids = {
        r["destinatario_id"]
        for r in db.consultar(
            "SELECT destinatario_id FROM solicitudes_amistad "
            "WHERE remitente_id=? AND estado='pendiente'",
            (uid,),
        )
    }
    excluir_ids = amigos_ids | pendientes_ids | {uid}
    return render_template("buscar.html", resultados=resultados, q=q,
                           excluir_ids=excluir_ids)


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


@controlador_amistad.route("/amistad/responder/<token>", methods=["GET", "POST"])
def responderPorToken(token: str):
    from app import servicio_amistades
    sol_id = servicio_amistades._tokens.get(token)
    if not sol_id:
        flash("El enlace ya fue usado o no es válido.", "error")
        return redirect(url_for("registro.login"))
    if request.method == "POST":
        aceptar = request.form.get("accion") == "aceptar"
        servicio_amistades._tokens.pop(token, None)
        servicio_amistades.responderSolicitud(sol_id, aceptar)
        flash("Solicitud aceptada." if aceptar else "Solicitud rechazada.", "info")
        return redirect(url_for("registro.login"))
    return render_template("responder_token.html", token=token)
