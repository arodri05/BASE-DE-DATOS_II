from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

# Inicializamos la aplicación Flask
app = Flask(__name__)

# Configuración de la base de datos SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Modelo de Usuarios
class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    correo = db.Column(db.String(120), unique=True, nullable=False)
    contraseña = db.Column(db.String(200), nullable=False)

# Modelo de Casos
class Caso(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    aseguradora = db.Column(db.String(100), nullable=False)
    cliente = db.Column(db.String(100), nullable=False)
    juzgado = db.Column(db.String(100), nullable=False)

# Crear la base de datos y las tablas si no existen
with app.app_context():
    db.create_all()

# Ruta de login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        correo = request.form['correo']
        contraseña = request.form['contraseña']

        usuario = Usuario.query.filter_by(correo=correo).first()

        if usuario and check_password_hash(usuario.contraseña, contraseña):
            # Si el login es correcto, redirige al menú principal
            return redirect(url_for('menu'))
        else:
            return jsonify({"error": "Credenciales inválidas"}), 401

    return render_template('login.html')

# Ruta del menú principal
@app.route('/menu')
def menu():
    return render_template('menu.html')

# Ruta de registro de usuarios
@app.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        nombre = request.form['nombre']
        correo = request.form['correo']
        contraseña = request.form['contraseña']

        # Verificar si el correo ya existe
        usuario_existente = Usuario.query.filter_by(correo=correo).first()
        if usuario_existente:
            return jsonify({"error": "El correo ya está registrado"}), 400

        # Encriptar contraseña
        contraseña_hash = generate_password_hash(contraseña)

        nuevo_usuario = Usuario(nombre=nombre, correo=correo, contraseña=contraseña_hash)
        db.session.add(nuevo_usuario)
        db.session.commit()

        return jsonify({"mensaje": "Usuario registrado con éxito"})
    return render_template('registro.html')

# Ruta para registrar nuevo caso
@app.route('/nuevo_caso', methods=['GET', 'POST'])
def nuevo_caso():
    if request.method == 'POST':
        aseguradora = request.form['aseguradora']
        cliente = request.form['cliente']
        juzgado = request.form['juzgado']

        nuevo = Caso(aseguradora=aseguradora, cliente=cliente, juzgado=juzgado)
        db.session.add(nuevo)
        db.session.commit()

        return jsonify({"mensaje": "Caso registrado con éxito"})
    return render_template('nuevo_caso.html')

# Ruta del dashboard conectada a la BD
@app.route('/dashboard')
def dashboard():
    casos = Caso.query.all()  # Obtiene todos los registros de la tabla
    return render_template('dashboard.html', casos=casos)

if __name__ == '__main__':
    app.run(debug=True)


