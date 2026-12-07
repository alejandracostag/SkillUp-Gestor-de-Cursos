from flask import Blueprint, request, redirect, render_template, session, flash, abort 
from models import User
from database import db

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET'])
def register_view():
    return render_template('auth/register.html')

@auth_bp.route('/register', methods=['POST'])
def register():
    username = request.form.get('username', '').strip()
    email = request.form.get('email', '').strip()
    password = request.form.get('password', '')
    
    if not username or not email or not password:
        flash("Faltan campos en el formulario.")
        return redirect('/auth/register')

    if User.query.filter_by(email=email).first():
        flash('El email ya está registrado.', "success")
        return redirect('/auth/register')

    new_user = User(username=username, email=email)
    new_user.set_password(password)
    db.session.add(new_user)
    db.session.commit()

    flash('Registro exitoso, ahora puedes iniciar sesión', "success")
    return redirect('/auth/login')

@auth_bp.route('/login', methods=['GET'])
def login_view():
    return render_template('auth/login.html')

@auth_bp.route('/login', methods=['POST'])
def login():
    email = request.form['email']
    password = request.form['password']

    user = User.query.filter_by(email=email).first()
    if user and user.check_password(password):
        session['user'] = {'id': user.id, 'username': user.username, 'email': user.email, 'role': user.role}
        flash('Inicio de sesión exitoso', "success")
        return redirect('/')
    else:
        flash('Correo o contraseña incorrectos', "error")
        return redirect('/auth/login')

@auth_bp.route('/logout')
def logout():
    session.pop('user', None)
    flash('Sesión cerrada correctamente', "success")
    return redirect('/')