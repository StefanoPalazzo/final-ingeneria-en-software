from flask import Blueprint, flash, redirect, render_template, request, session, url_for


controlador_amistad = Blueprint("amistad", __name__)


class ControladorAmistad:
    def buscar(self):
        if "usuario_id" not in session:
            return redirect(url_for("registro.login"))
        from app import servicio_usuarios
        q = request.args.get("q", "").strip()
        resultados = servicio_usuarios.buscarPorNombre(q, session["usuario_id"]) if q else []
        return render_template("buscar.html", resultados=resultados, q=q)

    def enviarSolicitud(self, destinatario_id: int):
        if "usuario_id" not in session:
            return redirect(url_for("registro.login"))
        from app import servicio_amistades
        ok = servicio_amistades.enviarSolicitud(session["usuario_id"], destinatario_id)
        flash("Solicitud enviada." if ok else "No se pudo enviar: ya son amigos o existe una solicitud.",
              "success" if ok else "info")
        return redirect(request.referrer or url_for("amistad.buscar"))

    def responderSolicitud(self, solicitud_id: int):
        if "usuario_id" not in session:
            return redirect(url_for("registro.login"))
        from app import servicio_amistades
        aceptar = request.form.get("accion") == "aceptar"
        ok = servicio_amistades.responderSolicitud(solicitud_id, aceptar, session["usuario_id"])
        flash(
            ("Solicitud aceptada." if aceptar else "Solicitud rechazada.") if ok
            else "La solicitud no existe o no te pertenece.",
            "success" if ok else "error",
        )
        return redirect(url_for("registro.home"))

    def responderSolicitudDesdeEmail(self, token: str):
        from app import servicio_amistades
        if request.method == "POST":
            aceptar = request.form.get("accion") == "aceptar"
            ok = servicio_amistades.responderSolicitudPorToken(token, aceptar)
            flash("Solicitud procesada." if ok else "El enlace ya no es válido.",
                  "success" if ok else "error")
            return redirect(url_for("registro.home") if "usuario_id" in session else url_for("registro.login"))
        return render_template("responder_solicitud.html", token=token)

    def eliminarAmistad(self, amigo_id: int):
        if "usuario_id" not in session:
            return redirect(url_for("registro.login"))
        from app import servicio_amistades
        ok = servicio_amistades.eliminarAmistad(session["usuario_id"], amigo_id)
        flash("Amistad eliminada." if ok else "La amistad no existe.", "info")
        return redirect(url_for("registro.home"))


_controlador = ControladorAmistad()
controlador_amistad.add_url_rule("/buscar", endpoint="buscar", view_func=_controlador.buscar)
controlador_amistad.add_url_rule("/solicitud/enviar/<int:destinatario_id>", endpoint="enviarSolicitud", view_func=_controlador.enviarSolicitud, methods=["POST"])
controlador_amistad.add_url_rule("/solicitud/responder/<int:solicitud_id>", endpoint="responderSolicitud", view_func=_controlador.responderSolicitud, methods=["POST"])
controlador_amistad.add_url_rule("/amistad/responder/<token>", endpoint="responderSolicitudDesdeEmail", view_func=_controlador.responderSolicitudDesdeEmail, methods=["GET", "POST"])
controlador_amistad.add_url_rule("/amistades/<int:amigo_id>/eliminar", endpoint="eliminarAmistad", view_func=_controlador.eliminarAmistad, methods=["POST"])
