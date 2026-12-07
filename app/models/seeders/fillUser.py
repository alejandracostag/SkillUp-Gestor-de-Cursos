from database import db
from models.user import User


def seedUser():
    usuarios = [
        {"username": "alejandra", "email": "alejandra@skillup.com", "password": "upm2026", "role": "admin"},
        {"username": "marcos", "email": "marcos@skillup.com", "password": "tecw123", "role": "user"},
        {"username": "irene", "email": "irene@skillup.com", "password": "claveIrene", "role": "user"},
        {"username": "david", "email": "david@skillup.com", "password": "david456", "role": "user"},
        {"username": "lucia", "email": "lucia@skillup.com", "password": "lucia789", "role": "user"},
        {"username": "pablo", "email": "pablo@skillup.com", "password": "pablo000", "role": "user"},
    ]

    for u in usuarios:
        # Evitar duplicados
        if User.query.filter_by(email=u["email"]).first():
            continue

        user = User(username=u["username"], email=u["email"], role=u["role"])
        user.set_password(u["password"])
        db.session.add(user)

    db.session.commit()
    print("User data inserted successfully.")