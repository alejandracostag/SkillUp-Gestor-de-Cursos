from flask import Blueprint, render_template, request, redirect, abort, url_for, flash, g
from functools import wraps

from models import User
from database import db
from access_control import check_session, check_role

usuarios_bp = Blueprint('usuarios', __name__)

def load_user(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        user_id = request.view_args.get("user_id")
        if user_id is not None:
            user = User.query.get(user_id)
            if user is None:
                abort(404)
            g.usuario = user
        return f(*args, **kwargs)
    return decorated


@usuarios_bp.after_request
def total_usuarios(response):
    response.headers["X-Total-Usuarios"] = str(User.query.count())
    return response


# ---------- LIST ----------
@usuarios_bp.route("/", methods=["GET"])
@check_session
@check_role
def usuarios_list():
    usuarios = User.query.all()
    return render_template("usuarios/list_usuarios.html", usuarios=usuarios)


# ---------- NEW ----------
@usuarios_bp.route("/new", methods=["GET"])
@check_session
@check_role
def usuarios_new():
    return render_template("usuarios/new_usuarios.html")


# ---------- CREATE ----------
@usuarios_bp.route("/", methods=["POST"])
@check_session
@check_role
def usuarios_create():
    username = request.form.get("username", "").strip()
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "")

    if len(username) < 3:
        flash("El username debe tener al menos 3 caracteres", "error")
        return redirect(url_for("usuarios.usuarios_new"))

    if "@" not in email or "." not in email:
        flash("El email no es válido", "error")
        return redirect(url_for("usuarios.usuarios_new"))

    # Evitar email duplicado
    if User.query.filter_by(email=email).first():
        flash("Ya existe un usuario con ese email", "error")
        return redirect(url_for("usuarios.usuarios_new"))

    user = User(
        username=username,
        email=email,
        role="user"
    )

    user.set_password(password)

    db.session.add(user)
    db.session.commit()

    flash("Usuario creado correctamente", "success")
    return redirect(url_for("usuarios.usuarios_list"))


# ---------- SHOW ----------
@usuarios_bp.route("/<string:user_id>", methods=["GET"])
@check_session
@check_role
@load_user
def usuarios_show(user_id):
    return render_template("usuarios/show_usuarios.html", usuario=g.usuario)


# ---------- EDIT ----------
@usuarios_bp.route("/<string:user_id>/edit", methods=["GET"])
@check_session
@check_role
@load_user
def usuarios_edit(user_id):
    return render_template("usuarios/edit_usuarios.html", usuario=g.usuario)


# ---------- UPDATE ----------
@usuarios_bp.route("/<string:user_id>/edit", methods=["POST"])
@check_session
@check_role
@load_user
def usuarios_update(user_id):
    usuario = g.usuario

    username = request.form.get("username", "").strip()
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "")

    if len(username) < 3:
        flash("El username debe tener al menos 3 caracteres", "error")
        return redirect(url_for("usuarios.usuarios_edit", user_id=user_id))

    if "@" not in email or "." not in email:
        flash("El email no es válido", "error")
        return redirect(url_for("usuarios.usuarios_edit", user_id=user_id))

    # Comprobar email duplicado
    existing = User.query.filter_by(email=email).first()
    if existing and existing.id != usuario.id:
        flash("Ya existe un usuario con ese email", "error")
        return redirect(url_for("usuarios.usuarios_edit", user_id=user_id))

    usuario.username = username
    usuario.email = email

    if password.strip() != "":
        usuario.set_password(password)

    db.session.commit()

    flash("Usuario editado correctamente", "success")
    return redirect(url_for("usuarios.usuarios_list"))


# ---------- DELETE ----------
@usuarios_bp.route("/<string:user_id>/delete", methods=["POST", "DELETE"])
@check_session
@check_role
@load_user
def usuarios_delete(user_id):
    db.session.delete(g.usuario)
    db.session.commit()

    flash("Usuario borrado correctamente", "success")
    return redirect(url_for("usuarios.usuarios_list"))