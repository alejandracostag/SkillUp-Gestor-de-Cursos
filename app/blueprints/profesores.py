from flask import Blueprint, render_template

profesores_bp = Blueprint('profesores', __name__)

datos_profesores = [
    {
        "id": 1,
        "nombre": "Ana Martínez",
        "estudios": "Administración y Dirección de Empresas",
        "especialidad": "Emprendimiento digital",
        "cursos": "Crea tu negocio online, Marketing para emprendedores",
        "experiencia": 7,
        "imagen": "profesora1.jpg"
    },
    {
        "id": 2,
        "nombre": "Carlos López",
        "estudios": "Ingeniería Informática",
        "especialidad": "Ciberseguridad y Redes",
        "cursos": "Seguridad en Internet, Protección de datos y hacking ético básico",
        "experiencia": 25,
        "imagen": "profesor1.avif"
    },
    {
        "id": 3,
        "nombre": "Elena Navarro",
        "estudios": "Filología Inglesa",
        "especialidad": "Inglés conversacional y preparación de exámenes",
        "cursos": "Inglés práctico para viajar, Preparación B2",
        "experiencia": 10,
        "imagen": "profesora2.webp"
    },
    {
        "id": 4,
        "nombre": "Luis García",
        "estudios": "Economía",
        "especialidad": "Inversión y finanzas personales",
        "cursos": "Inversión para principiantes, Gestión del ahorro",
        "experiencia": 15,
        "imagen": "profesor2.jpg"
    }
]


@profesores_bp.route('/')
def profesores():
    return render_template("profesores/profesores.html", datos_profesores=datos_profesores)

