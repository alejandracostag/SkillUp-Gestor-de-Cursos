from flask import Flask, render_template, request, send_from_directory, flash, redirect, url_for
import os
import blueprints
from methodOverride import MethodOverrideMiddleware
from werkzeug.exceptions import RequestEntityTooLarge

# Database y Migraciones
from sqlalchemy_utils import create_database, database_exists
from flask_migrate import Migrate
from database import db
from models import Curso, User 
import click
from flask.cli import with_appcontext

from flasgger import Swagger
from logger import logger
import logging


app = Flask(__name__, static_folder='public', static_url_path="", template_folder='templates')


# 1. Configuración básica para indicar que usamos el estándar OpenAPI 3
# Swagger / OpenAPI
app.config['SWAGGER'] = {
    'title': 'SkillUp API',
    'uiversion': 3,
    'openapi': '3.0.3'
}

# 2. Inicializamos Swagger indicándole dónde está nuestro archivo YAML manual
# Asumimos que openapi.yaml está en la misma carpeta que app.py
# Logging profesional
swagger = Swagger(app, template_file='openapi.yaml')


app.logger.handlers.clear()

for handler in logger.handlers:
    app.logger.addHandler(handler)

app.logger.setLevel(logging.INFO)

# También para Werkzeug (peticiones HTTP)
werkzeug_logger = logging.getLogger("werkzeug")
werkzeug_logger.handlers.clear()

for handler in logger.handlers:
    werkzeug_logger.addHandler(handler)

werkzeug_logger.setLevel(logging.INFO)

# Config app 
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5MB
app.config['UPLOAD_FOLDER'] = 'app/assets/images'
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'webp'}
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-key")

# Config MySQL 
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+mysqlconnector://root:YOUR_PASSWORD@localhost/SKILLUP"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

if not database_exists(app.config['SQLALCHEMY_DATABASE_URI']):
    create_database(app.config['SQLALCHEMY_DATABASE_URI'])

with app.app_context():
    db.create_all()

migrate = Migrate(app, db)

@click.command(name="seed")
@with_appcontext
def seed():
    from models.seeders import seedUser, seedCurso
    seedUser()
    seedCurso()

app.cli.add_command(seed)

# Blueprints 
app.register_blueprint(blueprints.cursos_bp, url_prefix='/cursos')
app.register_blueprint(blueprints.profesores_bp, url_prefix='/profesores')
app.register_blueprint(blueprints.usuarios_bp, url_prefix='/usuarios')
app.register_blueprint(blueprints.auth_bp, url_prefix='/auth')
app.register_blueprint(blueprints.api_v1_bp, url_prefix='/api/v1')

# Middlewares
app.wsgi_app = MethodOverrideMiddleware(app.wsgi_app)

@app.before_request
def method_override():
    if request.method == "POST":
        m = request.form.get("_method")
        if m:
            request.environ["REQUEST_METHOD"] = m.upper()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.errorhandler(404)
def error_404(e):
    return render_template("error404.html"), 404


@app.errorhandler(403)
def error_403(e):
    return render_template("error403.html"), 403

@app.errorhandler(500)
def error_500(e):
    return render_template("error500.html"), 500

@app.route('/download/<filename>')
def download(filename):
    return send_from_directory(os.path.join(app.root_path, 'assets/images'), filename)

@app.errorhandler(RequestEntityTooLarge)
def handle_large_file(e):
    flash("El fichero subido supera los 5MB", "error")
    return redirect(request.referrer or url_for("cursos.list"))

@app.route("/assets/<path:filename>")
def assets(filename):
    assets_root = os.path.join(app.root_path, "assets")
    return send_from_directory(assets_root, filename)

if __name__ == '__main__':
    app.run(debug=True)