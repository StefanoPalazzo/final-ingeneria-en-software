import os
from datetime import timedelta
from pathlib import Path

from flask import Flask, session
import click

from base_de_datos import BaseDeDatos
from email_service import EmailService
from servicios.servicio_album import ServicioAlbum
from servicios.servicio_amistades import ServicioAmistades
from servicios.servicio_grupos import ServicioGrupos
from servicios.servicio_usuarios import ServicioUsuarios


BASE_DIR = Path(__file__).resolve().parent

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("UMBOOK_SECRET_KEY", "umbook-desarrollo-cambiar-en-produccion"),
    PERMANENT_SESSION_LIFETIME=timedelta(minutes=30),
    MAX_CONTENT_LENGTH=20 * 1024 * 1024,
    UPLOAD_FOLDER=str(BASE_DIR / "static" / "uploads"),
)
Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)

db = BaseDeDatos(os.environ.get("UMBOOK_DB", str(BASE_DIR / "umbook.db")))
email_service = EmailService()

servicio_usuarios = ServicioUsuarios(db, email_service)
servicio_amistades = ServicioAmistades(db, email_service)
servicio_grupos = ServicioGrupos(db)
servicio_album = ServicioAlbum(db)

from controladores.controlador_album import controlador_album
from controladores.controlador_amistad import controlador_amistad
from controladores.controlador_grupos import controlador_grupos
from controladores.controlador_registro import controlador_registro
from controladores.controlador_admin import controlador_admin

app.register_blueprint(controlador_registro)
app.register_blueprint(controlador_amistad)
app.register_blueprint(controlador_grupos)
app.register_blueprint(controlador_album)
app.register_blueprint(controlador_admin)


@app.before_request
def renovarSesion():
    if "usuario_id" in session:
        session.permanent = True
        session.modified = True


@app.errorhandler(413)
def archivoDemasiadoGrande(_error):
    from flask import flash, redirect, request
    flash("El archivo supera el límite de 20 MB.", "error")
    return redirect(request.referrer or "/albumes")


@app.cli.command("hacer-admin")
@click.argument("usuario")
def hacerAdministrador(usuario: str):
    """Promueve un usuario existente al rol administrador."""
    existente = db.consultar_uno(
        "SELECT id FROM usuarios WHERE lower(usuario)=?", (usuario.lower(),)
    )
    if not existente:
        raise click.ClickException(f"No existe el usuario @{usuario}.")
    db.ejecutar(
        "UPDATE usuarios SET es_admin=1 WHERE lower(usuario)=?", (usuario.lower(),)
    )
    click.echo(f"Usuario @{usuario} promovido a administrador.")


@app.cli.command("avisar-cumpleanos")
def ejecutarAvisosCumpleanos():
    """Envía el resumen diario de cumpleaños pendiente."""
    enviados = servicio_usuarios.avisarCumpleaños()
    click.echo(f"Resúmenes enviados: {enviados}")
