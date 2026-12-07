from database import db
from models import Curso, User


def seedCurso():
    cursos = [
        {
            "nombre": "Python para Principiantes",
            "categoria": "Tecnología",
            "nivel": "Basico",
            "duracion": 20,
            "precio": 35,
            "certificado": True,
            "filename": None,
        },
        {
            "nombre": "Top Creator",
            "categoria": "Comunicación Digital",
            "nivel": "Intermedio",
            "duracion": 15,
            "precio": 30,
            "certificado": False,
            "filename": None,
        },
        {
            "nombre": "Luz de Bolsillo",
            "categoria": "Fotografía",
            "nivel": "Basico",
            "duracion": 10,
            "precio": 25,
            "certificado": False,
            "filename": None,
        },
        {
            "nombre": "Inglés Sin Filtro",
            "categoria": "Idiomas",
            "nivel": "Basico",
            "duracion": 25,
            "precio": 35,
            "certificado": True,
            "filename": None,
        },
        {
            "nombre": "Dinero Inteligente",
            "categoria": "Negocios y Finanzas",
            "nivel": "Avanzado",
            "duracion": 15,
            "precio": 30,
            "certificado": True,
            "filename": None,
        },
        {
            "nombre": "Chef de Supervivencia",
            "categoria": "Cocina",
            "nivel": "Basico",
            "duracion": 10,
            "precio": 20,
            "certificado": False,
            "filename": None,
        },
        {
            "nombre": "Caos bajo control",
            "categoria": "Bienestar y Crecimiento",
            "nivel": "Basico",
            "duracion": 5,
            "precio": 15,
            "certificado": False,
            "filename": None,
        },
        {
            "nombre": "Segunda Vida",
            "categoria": "Manualidades Artesanales",
            "nivel": "Intermedio",
            "duracion": 10,
            "precio": 25,
            "certificado": False,
            "filename": None
        }
    ]


    users = User.query.all()
    if not users:
        print("No hay usuarios en la BD. Ejecuta primero seedUser().")
        return

    for i, c in enumerate(cursos):
        # Evitar duplicados
        if Curso.query.filter_by(nombre=c["nombre"]).first():
            continue

        owner = users[i % len(users)]  # repartir cursos entre usuarios

        curso = Curso(
            nombre=c["nombre"],
            categoria=c["categoria"],
            nivel=c["nivel"],
            duracion=c["duracion"],
            precio=c["precio"],
            certificado=c["certificado"],
            filename=c["filename"],
            user_id=owner.id
        )

        db.session.add(curso)

    db.session.commit()
    print("Curso data inserted successfully.")