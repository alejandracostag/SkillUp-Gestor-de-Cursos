from flask import Blueprint, render_template, request, redirect, abort, url_for, current_app, flash, session
import os
import re
from functools import wraps

from handle_files import save_file, delete_file
from database import db
from models import Curso

from access_control import check_session, check_role

cursos_bp = Blueprint('cursos', __name__)

niveles = ["Basico", "Intermedio", "Avanzado"]
categorias = [
    "Tecnología",
    "Comunicación Digital",
    "Idiomas",
    "Negocios y Finanzas",
    "Cocina",
    "Bienestar y Crecimiento",
    "Fotografía",
    "Manualidades Artesanales",
]

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}
INVALID_NAME_CHARS = re.compile(r"[()/=]")


def allowed_file(filename: str) -> bool:
    if not filename or "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in ALLOWED_EXTENSIONS


def _cleanup_uploaded_file(filename: str) -> None:
    try:
        if not filename:
            return
        path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        if os.path.exists(path):
            os.remove(path)
    except Exception:
        pass


def load_curso(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        curso_id = request.view_args.get('curso_id')  

        if curso_id is None:
            return f(*args, **kwargs)
        
        user = session["user"]
        role = user["role"]
        
        query = Curso.query.filter_by(id=curso_id)
        if role != "admin":
            query = query.filter_by(user_id=user["id"])

        curso_requested = query.first()
        if curso_requested is None:
            abort(404)

        kwargs['curso'] = curso_requested
        return f(*args, **kwargs)
    return decorated_function


@cursos_bp.after_request
def total_cursos(response):
    response.headers["X-Total-Cursos"] = str(Curso.query.count())
    return response


# ---------- Rutas ----------

@cursos_bp.route('/', methods=['GET'])
def list():
    q = (request.args.get("q") or "").strip().lower()
    orden_precio = (request.args.get("orden_precio") or "").strip()

    dur_min_raw = (request.args.get("dur_min") or "").strip()
    dur_max_raw = (request.args.get("dur_max") or "").strip()

    nivel = (request.args.get("nivel") or "").strip()
    categoria = (request.args.get("categoria") or "").strip()

    query = Curso.query
    user = session.get("user")
    role = user.get("role")
    
    if role != "admin":
        query = query.filter(Curso.user_id == user["id"])

    if q:
        query = query.filter(Curso.nombre.ilike(f"%{q}%"))

    if nivel:
        query = query.filter(Curso.nivel == nivel)

    if categoria:
        query = query.filter(Curso.categoria == categoria)

    try:
        if dur_min_raw != "":
            dur_min = int(dur_min_raw)
            query = query.filter(Curso.duracion >= dur_min)
    except ValueError:
        pass

    try:
        if dur_max_raw != "":
            dur_max = int(dur_max_raw)
            query = query.filter(Curso.duracion <= dur_max)
    except ValueError:
        pass

    if orden_precio == "asc":
        query = query.order_by(Curso.precio.asc())
    elif orden_precio == "desc":
        query = query.order_by(Curso.precio.desc())

    filtrados = query.all()

    return render_template(
        "cursos/list.html",
        cursos=filtrados,
        niveles=niveles,
        categorias=categorias,
        q=q,
        dur_min=dur_min_raw,
        dur_max=dur_max_raw,
        nivel=nivel,
        categoria=categoria,
        orden_precio=orden_precio
    )


@cursos_bp.route('/<int:curso_id>', methods=['GET'])
@load_curso
def show(curso_id, curso):
    return render_template("cursos/show.html", curso=curso)


@cursos_bp.route('/new', methods=['GET'])
@check_session
@check_role
def new():
    return render_template("cursos/new.html", niveles=niveles, categorias=categorias)


@cursos_bp.route('/', methods=['POST'])
@check_session
@check_role
@save_file
def create(filename=None):
    nombre = (request.form.get("nombre") or "").strip()

    if not nombre or INVALID_NAME_CHARS.search(nombre):
        _cleanup_uploaded_file(filename)
        flash("Nombre inválido: no se permiten caracteres como ( ) / =.", "error")
        return redirect(url_for("cursos.new"))

    try:
        duracion = int(request.form.get("duracion"))
        if duracion <= 0 or duracion > 300:
            _cleanup_uploaded_file(filename)
            flash("Duración inválida: debe ser positiva y no superar 300 horas", "error")
            return redirect(url_for("cursos.new"))
    except (TypeError, ValueError):
        _cleanup_uploaded_file(filename)
        flash("Duración inválida: debe ser un número entero", "error")
        return redirect(url_for("cursos.new"))

    if filename and not allowed_file(filename):
        _cleanup_uploaded_file(filename)
        flash("La imagen subida no coincide con las extensiones permitidas (png, jpg, jpeg, webp)", "error")
        return redirect(url_for("cursos.new"))

    try:
        precio = int(request.form.get("precio"))
        if precio < 0:
            _cleanup_uploaded_file(filename)
            flash("Precio inválido: no puede ser negativo", "error")
            return redirect(url_for("cursos.new"))
    except (TypeError, ValueError):
        _cleanup_uploaded_file(filename)
        flash("Precio inválido: debe ser un número entero", "error")
        return redirect(url_for("cursos.new"))

    curso = Curso(
        nombre=nombre,
        categoria=request.form.get("categoria"),
        nivel=request.form.get("nivel"),
        duracion=duracion,
        precio=precio,
        certificado=(request.form.get("certificado") == "Sí"),
        filename=filename,
        user_id=session['user']['id']  
    )

    db.session.add(curso)
    db.session.commit()

    flash(f"Curso '{nombre}' creado correctamente", "success")
    return redirect(url_for('cursos.list'))


@cursos_bp.route('/<int:curso_id>/edit', methods=['GET'])
@check_session
@check_role
@load_curso
def edit(curso_id, curso):
    return render_template("cursos/edit.html", curso=curso, niveles=niveles, categorias=categorias)


@cursos_bp.route('/<int:curso_id>', methods=['PUT'])
@check_session
@check_role
@load_curso
@save_file
def update(curso_id, curso, filename=None):
    nombre = (request.form.get("nombre") or "").strip()

    if not nombre or INVALID_NAME_CHARS.search(nombre):
        _cleanup_uploaded_file(filename)
        flash("Nombre inválido: no se permiten caracteres como ( ) / =.", "error")
        return redirect(url_for("cursos.edit", curso_id=curso_id))

    try:
        duracion = int(request.form.get("duracion"))
        if duracion <= 0 or duracion > 300:
            _cleanup_uploaded_file(filename)
            flash("Duración inválida: debe ser positiva y no superar 300 horas", "error")
            return redirect(url_for("cursos.edit", curso_id=curso_id))
    except (TypeError, ValueError):
        _cleanup_uploaded_file(filename)
        flash("Duración inválida: debe ser un número entero", "error")
        return redirect(url_for("cursos.edit", curso_id=curso_id))

    if filename and not allowed_file(filename):
        _cleanup_uploaded_file(filename)
        flash("La imagen subida no coincide con las extensiones permitidas (png, jpg, jpeg, webp)", "error")
        return redirect(url_for("cursos.edit", curso_id=curso_id))

    try:
        precio = int(request.form.get("precio"))
        if precio < 0:
            _cleanup_uploaded_file(filename)
            flash("Precio inválido: no puede ser negativo.", "error")
            return redirect(url_for("cursos.edit", curso_id=curso_id))
    except (TypeError, ValueError):
        _cleanup_uploaded_file(filename)
        flash("Precio inválido: debe ser un número entero.", "error")
        return redirect(url_for("cursos.edit", curso_id=curso_id))

    curso.nombre = nombre
    curso.categoria = request.form.get("categoria")
    curso.nivel = request.form.get("nivel")
    curso.duracion = duracion
    curso.precio = precio
    curso.certificado = (request.form.get("certificado") == "Sí")

    if filename:
        old_image = getattr(curso, "filename", None)
        if old_image:
            old_path = os.path.join(current_app.config['UPLOAD_FOLDER'], old_image)
            if os.path.exists(old_path):
                os.remove(old_path)
        curso.filename = filename

    db.session.commit()

    flash(f"Curso '{nombre}' editado correctamente", "success")
    return redirect(url_for('cursos.list'))


@cursos_bp.route('/<int:curso_id>', methods=['DELETE'])
@check_session
@check_role
@load_curso
def delete(curso_id, curso):
    filename = getattr(curso, "filename", None)

    # 1) borrar imagen original
    if filename:
        try:
            img_path = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
            if os.path.exists(img_path):
                os.remove(img_path)
        except Exception:
            pass

        # 2) borrar thumbnail (si tienes carpeta configurada)
        try:
            thumb_folder = (
                current_app.config.get("THUMBNAIL_FOLDER")
                or current_app.config.get("THUMBNAILS_FOLDER")
            )

            if thumb_folder:
                thumb_path = os.path.join(thumb_folder, filename)
            else:
                # fallback típico: app/assets/thumbnails
                thumb_path = os.path.join(current_app.root_path, "assets", "thumbnails", filename)

            if os.path.exists(thumb_path):
                os.remove(thumb_path)
        except Exception:
            pass

    nombre = getattr(curso, "nombre", "")
    db.session.delete(curso)
    db.session.commit()

    flash(f"Curso '{nombre}' borrado correctamente", "success")
    return redirect(url_for('cursos.list'))