from flask import Flask, render_template, request, redirect, url_for, flash, session
from functools import wraps
import pyodbc
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'clave_secreta_formulario_2024'

CONNECTION_STRING = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=.\\SQLEXPRESS;"
    "DATABASE=RegistroUsuarios;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)


def get_db():
    return pyodbc.connect(CONNECTION_STRING)


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "usuario_id" not in session:
            flash("Debes iniciar sesion para acceder.", "error")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


@app.route("/")
def index():
    return redirect(url_for("login"))


@app.route("/nuevo")
def nuevo():
    return render_template("index.html")


@app.route("/registro", methods=["POST"])
def registro():
    nombre                = request.form.get("nombre", "").strip()
    apellido              = request.form.get("apellido", "").strip()
    email                 = request.form.get("email", "").strip().lower()
    password              = request.form.get("password", "")
    confirm_password      = request.form.get("confirm_password", "")
    telefono              = request.form.get("telefono", "").strip()
    direccion             = request.form.get("direccion", "").strip()
    codigo_postal         = request.form.get("codigo_postal", "").strip()
    fecha_nacimiento      = request.form.get("fecha_nacimiento", "").strip() or None
    tipo_identificacion   = request.form.get("tipo_identificacion", "").strip()
    numero_identificacion = request.form.get("numero_identificacion", "").strip()


    if not all([nombre, apellido, email, password, tipo_identificacion, numero_identificacion]):
        flash("Por favor completa todos los campos obligatorios.", "error")
        return redirect(url_for("nuevo"))

    if password != confirm_password:
        flash("Las contrasenas no coinciden.", "error")
        return redirect(url_for("nuevo"))

    if len(password) < 6:
        flash("La contrasena debe tener al menos 6 caracteres.", "error")
        return redirect(url_for("nuevo"))

    password_hash  = generate_password_hash(password)
    fecha_registro = datetime.now()

    sql = (
        "INSERT INTO usuarios (nombre,apellido,email,password_hash,telefono,"
        "direccion,codigo_postal,fecha_nacimiento,tipo_identificacion,"
        "numero_identificacion,fecha_registro)"
        " VALUES (?,?,?,?,?,?,?,?,?,?,?)"
    )

    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(sql, (
            nombre, apellido, email, password_hash,
            telefono or None, direccion or None,
            codigo_postal or None, fecha_nacimiento,
            tipo_identificacion, numero_identificacion,
            fecha_registro
        ))
        conn.commit()
        conn.close()
        flash("Registro exitoso! Ya puedes iniciar sesion.", "success")
        return redirect(url_for("login"))
    except pyodbc.IntegrityError:
        flash("El correo electronico ya esta registrado.", "error")
        return redirect(url_for("nuevo"))
    except pyodbc.Error as e:
        flash("Error de base de datos: " + str(e), "error")
        return redirect(url_for("nuevo"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if "usuario_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email    = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Ingresa tu correo y contrasena.", "error")
            return render_template("login.html")

        try:
            conn   = get_db()
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id,nombre,apellido,password_hash FROM usuarios WHERE email=?",
                (email,)
            )
            row = cursor.fetchone()
            conn.close()

            if row and check_password_hash(row[3], password):
                session["usuario_id"]       = row[0]
                session["usuario_nombre"]   = row[1]
                session["usuario_apellido"] = row[2]
                session["usuario_email"]    = email
                flash("Bienvenido de nuevo, " + row[1] + "!", "success")
                return redirect(url_for("dashboard"))
            else:
                flash("Correo o contrasena incorrectos.", "error")
                return render_template("login.html")

        except pyodbc.Error as e:
            flash("Error de conexion: " + str(e), "error")
            return render_template("login.html")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Sesion cerrada correctamente.", "success")
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")


@app.route("/usuarios")
@login_required
def usuarios():
    sql = (
        "SELECT id,nombre,apellido,email,telefono,direccion,codigo_postal,"
        "fecha_nacimiento,tipo_identificacion,numero_identificacion,"
        "razon_social,nit_rfc,direccion_fiscal,fecha_registro "
        "FROM usuarios ORDER BY fecha_registro DESC"
    )
    try:
        conn   = get_db()
        cursor = conn.cursor()
        cursor.execute(sql)
        cols  = [c[0] for c in cursor.description]
        rows  = cursor.fetchall()
        conn.close()
        lista = [dict(zip(cols, r)) for r in rows]
        return render_template("users.html", usuarios=lista)
    except pyodbc.Error as e:
        flash("Error al conectar con la base de datos: " + str(e), "error")
        return render_template("users.html", usuarios=[])



@app.route("/juego")
@login_required
def juego():
    return render_template("game.html")


if __name__ == "__main__":
    try:
        c = get_db()
        c.close()
        print("Conexion a SQL Server Express exitosa.")
    except Exception as e:
        print("No se pudo conectar:", e)
        print("Ejecuta crear_bd.sql en SSMS primero.")
    print("Servidor en http://127.0.0.1:5000")
    app.run(debug=True)