from flask import Flask
from base_de_datos import BaseDeDatos
from email_service import EmailService
from servicios.servicio_usuarios import ServicioUsuarios
from servicios.servicio_amistades import ServicioAmistades
from servicios.servicio_grupos import ServicioGrupos
from servicios.servicio_album import ServicioAlbum

app = Flask(__name__)
app.secret_key = "umbook-secret-key-2025"

db = BaseDeDatos("umbook.db")
email_service = EmailService()

servicio_usuarios = ServicioUsuarios(db)
servicio_amistades = ServicioAmistades(db, email_service)
servicio_grupos = ServicioGrupos(db)
servicio_album = ServicioAlbum(db)

from controladores.controlador_registro import controlador_registro
from controladores.controlador_amistad import controlador_amistad
from controladores.controlador_grupos import controlador_grupos
from controladores.controlador_album import controlador_album

app.register_blueprint(controlador_registro)
app.register_blueprint(controlador_amistad)
app.register_blueprint(controlador_grupos)
app.register_blueprint(controlador_album)
