from flask import (Blueprint, render_template, request,
                   redirect, url_for, session, flash)

controlador_album = Blueprint("album", __name__)


@controlador_album.route("/albumes")
def listarAlbumes():
    if "usuario_id" not in session:
        return redirect(url_for("registro.login"))
    from app import servicio_album
    albumes = servicio_album.obtenerAlbumesDeUsuario(session["usuario_id"])
    return render_template("album.html", albumes=albumes)


@controlador_album.route("/albumes/crear", methods=["POST"])
def crearAlbum():
    if "usuario_id" not in session:
        return redirect(url_for("registro.login"))
    from app import servicio_album
    nombre = request.form.get("nombre", "").strip()
    permiso_visual = request.form.get("permiso_visual", "publico")
    permiso_comentario = request.form.get("permiso_comentario", "publico")
    if nombre:
        servicio_album.crearAlbum(nombre, session["usuario_id"],
                                  permiso_visual, permiso_comentario)
        flash(f"Álbum '{nombre}' creado.", "success")
    return redirect(url_for("album.listarAlbumes"))


@controlador_album.route("/albumes/<int:album_id>/foto", methods=["POST"])
def agregarFoto(album_id: int):
    if "usuario_id" not in session:
        return redirect(url_for("registro.login"))
    from app import servicio_album, db
    album = db.consultar_uno("SELECT usuario_id FROM albumes WHERE id=?", (album_id,))
    if not album or album["usuario_id"] != session["usuario_id"]:
        flash("No tenés permiso para modificar este álbum.", "error")
        return redirect(url_for("album.listarAlbumes"))
    url = request.form.get("url", "").strip()
    if url:
        servicio_album.agregarFoto(album_id, url)
        flash("Foto agregada.", "success")
    return redirect(url_for("album.listarAlbumes"))


@controlador_album.route("/fotos/<int:foto_id>/comentar", methods=["POST"])
def comentarFoto(foto_id: int):
    if "usuario_id" not in session:
        return redirect(url_for("registro.login"))
    from app import servicio_album
    contenido = request.form.get("contenido", "").strip()
    if contenido:
        servicio_album.agregarComentario(foto_id, contenido, session["usuario_id"])
    return redirect(url_for("album.listarAlbumes"))
