from flask import Blueprint, render_template, request, redirect, url_for, session, flash

controlador_registro = Blueprint("registro", __name__)


@controlador_registro.route("/registro", methods=["GET", "POST"])
def registro():
    from app import servicio_usuarios
    if request.method == "POST":
        nombre = request.form["nombre"].strip()
        apellido = request.form["apellido"].strip()
        email = request.form["email"].strip()
        usuario = request.form["usuario"].strip()
        contraseña = request.form["contraseña"]

        if not all([nombre, apellido, email, usuario, contraseña]):
            flash("Todos los campos son obligatorios.", "error")
            return render_template("registro.html")

        import re
        if not re.search(r"[A-Z]", contraseña) or not re.search(r"\d", contraseña):
            flash("La contraseña debe tener al menos una mayúscula y un número.", "error")
            return render_template("registro.html")

        nuevo = servicio_usuarios.registrar(nombre, apellido, email, usuario, contraseña)
        if nuevo is None:
            flash("El email o nombre de usuario ya está registrado.", "error")
            return render_template("registro.html")

        flash("Usuario registrado correctamente. Iniciá sesión.", "success")
        return redirect(url_for("registro.login"))

    return render_template("registro.html")


@controlador_registro.route("/login", methods=["GET", "POST"])
def login():
    from app import servicio_usuarios
    if request.method == "POST":
        usuario = request.form["usuario"].strip()
        contraseña = request.form["contraseña"]
        user = servicio_usuarios.iniciarSesion(usuario, contraseña)
        if user:
            session["usuario_id"] = user["id"]
            session["usuario"] = user["usuario"]
            return redirect(url_for("registro.home"))
        flash("Credenciales inválidas.", "error")

    return render_template("login.html")


@controlador_registro.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("registro.login"))


@controlador_registro.route("/")
def home():
    if "usuario_id" not in session:
        return redirect(url_for("registro.login"))
    from app import servicio_usuarios, servicio_amistades, db
    uid = session["usuario_id"]
    user = servicio_usuarios.obtenerPorId(uid)
    amigos = servicio_amistades.obtenerAmigos(uid)
    solicitudes = servicio_amistades.obtenerSolicitudesPendientes(uid)
    publicaciones = db.consultar(
        "SELECT pm.contenido, pm.fecha, u.nombre, u.usuario "
        "FROM publicaciones_muro pm "
        "JOIN muros m ON m.id = pm.muro_id "
        "JOIN usuarios u ON u.id = pm.autor_id "
        "WHERE m.usuario_id IN ("
        "  SELECT usuario2_id FROM amistades WHERE usuario1_id=?"
        "  UNION SELECT ?"
        ") ORDER BY pm.fecha DESC LIMIT 30",
        (uid, uid),
    )
    return render_template("home.html", user=user, amigos=amigos,
                           solicitudes=solicitudes, publicaciones=publicaciones)


@controlador_registro.route("/publicar", methods=["POST"])
def publicar():
    if "usuario_id" not in session:
        return redirect(url_for("registro.login"))
    from app import db
    uid = session["usuario_id"]
    contenido = request.form.get("contenido", "").strip()
    if contenido:
        muro = db.consultar_uno("SELECT id FROM muros WHERE usuario_id=?", (uid,))
        if muro:
            db.ejecutar(
                "INSERT INTO publicaciones_muro (contenido,muro_id,autor_id) VALUES (?,?,?)",
                (contenido, muro["id"], uid),
            )
    return redirect(url_for("registro.home"))
