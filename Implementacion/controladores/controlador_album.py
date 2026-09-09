from pathlib import Path
from uuid import uuid4

from flask import (Blueprint, current_app, flash, redirect, render_template,
                   request, send_from_directory, session, url_for)
from werkzeug.utils import secure_filename


controlador_album = Blueprint("album", __name__)
EXTENSIONES_PERMITIDAS = {"jpg", "jpeg", "png"}


class ControladorAlbum:
    def _idsFormulario(self, nombre: str) -> list[int]:
        return [int(valor) for valor in request.form.getlist(nombre) if valor.isdigit()]

    def listarAlbumes(self):
        if "usuario_id" not in session:
            return redirect(url_for("registro.login"))
        from app import servicio_album, servicio_grupos
        albumes = servicio_album.obtenerAlbumesDeUsuario(session["usuario_id"])
        album_id = request.args.get("album_id", type=int)
        seleccionado = servicio_album.obtenerAlbum(album_id, session["usuario_id"]) if album_id else None
        if not seleccionado and albumes:
            seleccionado = servicio_album.obtenerAlbum(albumes[0]["id"], session["usuario_id"])
        return render_template(
            "album.html", albumes=albumes, seleccionado=seleccionado,
            grupos=servicio_grupos.obtenerGruposPropios(session["usuario_id"]),
        )

    def verAlbum(self, album_id: int):
        if "usuario_id" not in session:
            return redirect(url_for("registro.login"))
        from app import servicio_album
        seleccionado = servicio_album.obtenerAlbum(album_id, session["usuario_id"])
        if not seleccionado:
            flash("El álbum no existe o no tenés permiso para verlo.", "error")
            return redirect(url_for("registro.home"))
        albumes = servicio_album.obtenerAlbumesVisibles(
            seleccionado["usuario_id"], session["usuario_id"]
        )
        return render_template(
            "album.html", albumes=albumes, seleccionado=seleccionado,
            grupos=[], solo_lectura=seleccionado["usuario_id"] != session["usuario_id"],
        )

    def servirFoto(self, nombre: str):
        if "usuario_id" not in session:
            return redirect(url_for("registro.login"))
        from app import servicio_album
        if not servicio_album.puedeVerFoto(nombre, session["usuario_id"]):
            return "No autorizado", 403
        return send_from_directory(current_app.config["UPLOAD_FOLDER"], nombre)

    def crearAlbum(self):
        if "usuario_id" not in session:
            return redirect(url_for("registro.login"))
        from app import servicio_album
        nombre = request.form.get("nombre", "").strip()
        if not nombre:
            flash("El nombre del álbum es obligatorio.", "error")
            return redirect(url_for("album.listarAlbumes"))
        album = servicio_album.crearAlbum(
            nombre[:80], session["usuario_id"],
            request.form.get("permiso_visual", "publico"),
            request.form.get("permiso_comentario", "publico"),
            request.form.get("descripcion", "").strip()[:300],
        )
        servicio_album.definirPermisos(
            album["id"], request.form.get("permiso_visual", "publico"),
            request.form.get("permiso_comentario", "publico"), session["usuario_id"],
            self._idsFormulario("grupos_visual"), self._idsFormulario("grupos_comentario"),
        )
        flash(f"Álbum '{nombre}' creado.", "success")
        return redirect(url_for("album.listarAlbumes", album_id=album["id"]))

    def agregarFoto(self, album_id: int):
        if "usuario_id" not in session:
            return redirect(url_for("registro.login"))
        from app import servicio_album
        # Validar propiedad antes de escribir un archivo local: evita archivos huérfanos.
        album = servicio_album.obtenerAlbum(album_id, session["usuario_id"])
        if not album or album["usuario_id"] != session["usuario_id"]:
            flash("No tenés permiso sobre ese álbum.", "error")
            return redirect(url_for("album.listarAlbumes", album_id=album_id))

        archivo = request.files.get("foto")
        url = request.form.get("url", "").strip()
        if archivo and archivo.filename:
            extension = archivo.filename.rsplit(".", 1)[-1].lower() if "." in archivo.filename else ""
            if extension not in EXTENSIONES_PERMITIDAS or archivo.mimetype not in {
                "image/jpeg", "image/png"
            }:
                flash("Formato no admitido. Usá JPG o PNG.", "error")
                return redirect(url_for("album.listarAlbumes", album_id=album_id))
            nombre = f"{uuid4().hex}-{secure_filename(archivo.filename)}"
            archivo.save(Path(current_app.config["UPLOAD_FOLDER"]) / nombre)
            url = url_for("album.servirFoto", nombre=nombre)
        if not url:
            flash("Seleccioná una imagen o ingresá una URL.", "error")
            return redirect(url_for("album.listarAlbumes", album_id=album_id))
        foto = servicio_album.agregarFoto(
            album_id, url, session["usuario_id"], request.form.get("titulo", "").strip()[:80],
            request.form.get("descripcion", "").strip()[:300],
        )
        flash("Foto agregada." if foto else "No tenés permiso sobre ese álbum.",
              "success" if foto else "error")
        return redirect(url_for("album.listarAlbumes", album_id=album_id))

    def comentarFoto(self, foto_id: int):
        if "usuario_id" not in session:
            return redirect(url_for("registro.login"))
        from app import servicio_album
        contenido = request.form.get("contenido", "").strip()
        album_id = request.form.get("album_id", type=int)
        comentario = servicio_album.agregarComentario(foto_id, contenido, session["usuario_id"]) if contenido else None
        flash("Comentario publicado." if comentario else "No se pudo publicar: revisá permisos y contenido.",
              "success" if comentario else "error")
        volver = request.form.get("volver")
        return redirect(volver or url_for("album.listarAlbumes", album_id=album_id))

    def gestionarAlbum(self, album_id: int):
        if "usuario_id" not in session:
            return redirect(url_for("registro.login"))
        from app import servicio_album
        ok = servicio_album.actualizarAlbum(
            album_id, session["usuario_id"], nombre=request.form.get("nombre", "").strip(),
            descripcion=request.form.get("descripcion", "").strip()[:300],
            permiso_visual=request.form.get("permiso_visual", "publico"),
            permiso_comentario=request.form.get("permiso_comentario", "publico"),
        )
        if ok:
            servicio_album.definirPermisos(
                album_id, request.form.get("permiso_visual", "publico"),
                request.form.get("permiso_comentario", "publico"), session["usuario_id"],
                self._idsFormulario("grupos_visual"), self._idsFormulario("grupos_comentario"),
            )
        flash("Álbum actualizado." if ok else "No tenés permiso para editarlo.",
              "success" if ok else "error")
        return redirect(url_for("album.listarAlbumes", album_id=album_id))

    def eliminarAlbum(self, album_id: int):
        if "usuario_id" not in session:
            return redirect(url_for("registro.login"))
        from app import servicio_album
        ok = servicio_album.eliminarAlbum(album_id, session["usuario_id"])
        flash("Álbum eliminado." if ok else "No tenés permiso para eliminarlo.",
              "success" if ok else "error")
        return redirect(url_for("album.listarAlbumes"))

    def eliminarFoto(self, foto_id: int):
        if "usuario_id" not in session:
            return redirect(url_for("registro.login"))
        from app import servicio_album
        album_id = request.form.get("album_id", type=int)
        url = servicio_album.eliminarFoto(foto_id, session["usuario_id"])
        if url and url.startswith("/media/fotos/"):
            ruta = Path(current_app.config["UPLOAD_FOLDER"]) / url.rsplit("/", 1)[-1]
            ruta.unlink(missing_ok=True)
        flash("Foto eliminada." if url else "No tenés permiso para eliminarla.",
              "success" if url else "error")
        return redirect(url_for("album.listarAlbumes", album_id=album_id))

    def eliminarComentario(self, comentario_id: int):
        if "usuario_id" not in session:
            return redirect(url_for("registro.login"))
        from app import servicio_album
        album_id = request.form.get("album_id", type=int)
        ok = servicio_album.eliminarComentario(comentario_id, session["usuario_id"])
        flash("Comentario eliminado." if ok else "No tenés permiso para eliminarlo.",
              "success" if ok else "error")
        return redirect(request.form.get("volver") or url_for("album.listarAlbumes", album_id=album_id))

    def modificarComentario(self, comentario_id: int):
        if "usuario_id" not in session:
            return redirect(url_for("registro.login"))
        from app import servicio_album
        album_id = request.form.get("album_id", type=int)
        ok = servicio_album.modificarComentario(
            comentario_id, session["usuario_id"], request.form.get("contenido", "").strip()
        )
        flash("Comentario actualizado." if ok else "No se pudo actualizar el comentario.",
              "success" if ok else "error")
        destino = request.form.get("volver")
        return redirect(destino or url_for("album.listarAlbumes", album_id=album_id))


_controlador = ControladorAlbum()
controlador_album.add_url_rule("/albumes", endpoint="listarAlbumes", view_func=_controlador.listarAlbumes)
controlador_album.add_url_rule("/albumes/ver/<int:album_id>", endpoint="verAlbum", view_func=_controlador.verAlbum)
controlador_album.add_url_rule("/media/fotos/<path:nombre>", endpoint="servirFoto", view_func=_controlador.servirFoto)
controlador_album.add_url_rule("/albumes/crear", endpoint="crearAlbum", view_func=_controlador.crearAlbum, methods=["POST"])
controlador_album.add_url_rule("/albumes/<int:album_id>/foto", endpoint="agregarFoto", view_func=_controlador.agregarFoto, methods=["POST"])
controlador_album.add_url_rule("/fotos/<int:foto_id>/comentar", endpoint="comentarFoto", view_func=_controlador.comentarFoto, methods=["POST"])
controlador_album.add_url_rule("/albumes/<int:album_id>/editar", endpoint="gestionarAlbum", view_func=_controlador.gestionarAlbum, methods=["POST"])
controlador_album.add_url_rule("/albumes/<int:album_id>/eliminar", endpoint="eliminarAlbum", view_func=_controlador.eliminarAlbum, methods=["POST"])
controlador_album.add_url_rule("/fotos/<int:foto_id>/eliminar", endpoint="eliminarFoto", view_func=_controlador.eliminarFoto, methods=["POST"])
controlador_album.add_url_rule("/comentarios/<int:comentario_id>/eliminar", endpoint="eliminarComentario", view_func=_controlador.eliminarComentario, methods=["POST"])
controlador_album.add_url_rule("/comentarios/<int:comentario_id>/editar", endpoint="modificarComentario", view_func=_controlador.modificarComentario, methods=["POST"])
