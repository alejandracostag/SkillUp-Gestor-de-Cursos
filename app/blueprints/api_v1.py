from flask import Blueprint, jsonify, request
from pydantic import ValidationError

from database import db
from models import Curso, User
from dto.curso_dto import CursoResponseDTO, NewCursoDTO, EditCursoDTO
from services.books_service import search_books_for_course, search_books_by_title
from logger import logger

api_v1_bp = Blueprint("api_v1", __name__)


def map_category_to_query(categoria: str) -> str:
    categoria = categoria.strip().lower()

    mapping = {
        "tecnologia": "technology programming software computer science",
        "tecnología": "technology programming software computer science",

        "cocina": "cooking recipes gastronomy culinary cuisine",

        "bienestar y crecimiento": "wellness personal growth self-help mindfulness",
        "bienestar": "wellness personal growth self-help mindfulness",

        "negocios y finanzas": "business finance entrepreneurship investing economics",
        "negocios": "business finance entrepreneurship investing economics",
        "finanzas": "business finance entrepreneurship investing economics",

        "manualidades artesanales": "crafts handmade diy artisan sewing crochet embroidery",
        "manualidades": "crafts handmade diy artisan sewing crochet embroidery",
        "artesanales": "crafts handmade diy artisan sewing crochet embroidery",

        "comunicacion digital": "digital communication social media internet online content",
        "comunicación digital": "digital communication social media internet online content",

        "idiomas": "language learning grammar vocabulary languages english spanish french",
        "fotografia": "photography camera composition lighting portrait exposure",
        "fotografía": "photography camera composition lighting portrait exposure",
    }

    return mapping.get(categoria, categoria)


def filter_books_by_category(books: list[dict], categoria: str) -> list[dict]:
    categoria = categoria.strip().lower()

    keywords_map = {
        "tecnologia": [
            "technology", "computer", "software", "programming", "coding",
            "python", "java", "web", "database", "algorithm", "data",
            "tecnologia", "informatica", "programacion", "datos"
        ],
        "tecnología": [
            "technology", "computer", "software", "programming", "coding",
            "python", "java", "web", "database", "algorithm", "data",
            "tecnologia", "informatica", "programacion", "datos"
        ],

        "cocina": [
            "cook", "cooking", "recipe", "recipes", "kitchen", "chef",
            "food", "gastronomy", "culinary", "baking", "cuisine",
            "cocina", "receta", "recetas", "gastronomia", "culinaria", "comida"
        ],

        "bienestar y crecimiento": [
            "wellness", "growth", "self", "mindfulness", "meditation",
            "habit", "habits", "personal", "healing", "psychology",
            "motivation", "resilience",
            "bienestar", "crecimiento", "autoayuda", "meditacion", "habitos",
            "salud", "psicologia", "motivacion"
        ],
        "bienestar": [
            "wellness", "growth", "self", "mindfulness", "meditation",
            "habit", "habits", "personal", "healing", "psychology",
            "motivation", "resilience",
            "bienestar", "crecimiento", "autoayuda", "meditacion", "habitos",
            "salud", "psicologia", "motivacion"
        ],

        "negocios y finanzas": [
            "business", "finance", "financial", "money", "invest",
            "investing", "economics", "entrepreneur", "startup",
            "marketing", "management", "leadership",
            "negocios", "finanzas", "financiero", "dinero", "inversion",
            "economia", "emprendimiento", "empresa", "gestion", "liderazgo"
        ],
        "negocios": [
            "business", "finance", "financial", "money", "invest",
            "investing", "economics", "entrepreneur", "startup",
            "marketing", "management", "leadership",
            "negocios", "finanzas", "financiero", "dinero", "inversion",
            "economia", "emprendimiento", "empresa", "gestion", "liderazgo"
        ],
        "finanzas": [
            "business", "finance", "financial", "money", "invest",
            "investing", "economics", "entrepreneur", "startup",
            "marketing", "management", "leadership",
            "negocios", "finanzas", "financiero", "dinero", "inversion",
            "economia", "emprendimiento", "empresa", "gestion", "liderazgo"
        ],

        "manualidades artesanales": [
            "craft", "crafts", "handmade", "diy", "artisan", "artisanal",
            "sewing", "knit", "knitting", "crochet", "embroidery",
            "paper", "wood", "ceramic",
            "manualidades", "artesanal", "hecho a mano", "bricolaje",
            "costura", "tejido", "bordado", "papel", "madera", "ceramica"
        ],
        "manualidades": [
            "craft", "crafts", "handmade", "diy", "artisan", "artisanal",
            "sewing", "knit", "knitting", "crochet", "embroidery",
            "paper", "wood", "ceramic",
            "manualidades", "artesanal", "hecho a mano", "bricolaje",
            "costura", "tejido", "bordado", "papel", "madera", "ceramica"
        ],
        "artesanales": [
            "craft", "crafts", "handmade", "diy", "artisan", "artisanal",
            "sewing", "knit", "knitting", "crochet", "embroidery",
            "paper", "wood", "ceramic",
            "manualidades", "artesanal", "hecho a mano", "bricolaje",
            "costura", "tejido", "bordado", "papel", "madera", "ceramica"
        ],

        "comunicacion digital": [
            "digital", "communication", "media", "social", "internet",
            "online", "content", "network", "platform",
            "comunicacion", "redes", "sociales", "contenido", "medios"
        ],
        "comunicación digital": [
            "digital", "communication", "media", "social", "internet",
            "online", "content", "network", "platform",
            "comunicacion", "redes", "sociales", "contenido", "medios"
        ],

        "idiomas": [
            "language", "languages", "grammar", "vocabulary", "english",
            "Spanish", "French", "German", "Italian", "learn",
            "learning", "linguistics", "conversation",
            "idiomas", "idioma", "gramatica", "vocabulario", "ingles",
            "español", "frances", "aleman", "italiano", "conversacion"
        ],

        "fotografia": [
            "photo", "photography", "camera", "lens", "lighting",
            "composition", "portrait", "exposure", "image", "visual",
            "photographer",
            "fotografia", "foto", "camara", "lente", "iluminacion",
            "composicion", "retrato", "exposicion", "imagen", "fotografo"
        ],
        "fotografía": [
            "photo", "photography", "camera", "lens", "lighting",
            "composition", "portrait", "exposure", "image", "visual",
            "photographer",
            "fotografia", "foto", "camara", "lente", "iluminacion",
            "composicion", "retrato", "exposicion", "imagen", "fotografo"
        ],
    }

    keywords = keywords_map.get(categoria, [])
    if not keywords:
        return books

    filtered = []
    for book in books:
        title = (book.get("title") or "").lower()
        author = (book.get("author_name") or "").lower()

        if any(keyword in title for keyword in keywords) or any(keyword in author for keyword in keywords):
            filtered.append(book)

    return filtered


@api_v1_bp.route("/cursos", methods=["GET"])
def get_all_cursos():
    logger.info("GET /api/v1/cursos")

    cursos = Curso.query.all()
    cursos_dto = [CursoResponseDTO.model_validate(curso).model_dump() for curso in cursos]

    return jsonify(cursos_dto), 200


@api_v1_bp.route("/cursos/<int:curso_id>", methods=["GET"])
async def get_curso_by_id(curso_id: int):
    logger.info(f"GET /api/v1/cursos/{curso_id}")

    curso = Curso.query.get(curso_id)
    if curso is None:
        logger.warning(f"Curso {curso_id} no encontrado")
        return jsonify({"error": f"Curso {curso_id} no encontrado"}), 404

    recommended_books = await search_books_by_title(curso.nombre)

    if not recommended_books:
        fallback_query = map_category_to_query(curso.categoria)

        logger.info(
            f"No se encontraron libros por título '{curso.nombre}', "
            f"probando con categoría '{curso.categoria}' -> consulta '{fallback_query}'"
        )

        recommended_books = await search_books_for_course(fallback_query)
        filtered_books = filter_books_by_category(recommended_books, curso.categoria)
        
        if filtered_books:
            recommended_books = filtered_books

    dto = CursoResponseDTO.model_validate(curso)
    response = dto.model_dump()
    response["recommended_books"] = recommended_books

    return jsonify(response), 200


@api_v1_bp.route("/cursos", methods=["POST"])
def create_curso():
    logger.info("POST /api/v1/cursos")

    body = request.get_json(silent=True)
    if body is None:
        logger.warning("JSON ausente o inválido")
        return jsonify({"error": "El cuerpo de la petición debe ser JSON válido"}), 400

    try:
        dto = NewCursoDTO.model_validate(body)

        user = User.query.get(dto.user_id)
        if user is None:
            logger.warning(f"Usuario {dto.user_id} no encontrado")
            return jsonify({"error": f"Usuario {dto.user_id} no encontrado"}), 404

        curso = Curso(
            nombre=dto.nombre,
            categoria=dto.categoria,
            nivel=dto.nivel,
            duracion=dto.duracion,
            precio=dto.precio,
            certificado=dto.certificado,
            user_id=dto.user_id
        )

        db.session.add(curso)
        db.session.commit()

        response_dto = CursoResponseDTO.model_validate(curso)
        return jsonify(response_dto.model_dump()), 201

    except ValidationError as e:
        logger.warning(f"Error de validación creando curso: {e.errors()}")
        return jsonify({"error": "Error de validación", "detalles": e.errors()}), 400

    except Exception as e:
        logger.error(f"Error interno creando curso: {e}")
        db.session.rollback()
        return jsonify({"error": "Error interno del servidor"}), 500


@api_v1_bp.route("/cursos/<int:curso_id>", methods=["PUT"])
def update_curso(curso_id: int):
    logger.info(f"PUT /api/v1/cursos/{curso_id}")

    curso = Curso.query.get(curso_id)
    if curso is None:
        logger.warning(f"Curso {curso_id} no encontrado")
        return jsonify({"error": f"Curso {curso_id} no encontrado"}), 404

    body = request.get_json(silent=True)
    if body is None:
        logger.warning("JSON ausente o inválido")
        return jsonify({"error": "El cuerpo de la petición debe ser JSON válido"}), 400

    try:
        dto = EditCursoDTO.model_validate(body)
        campos_actualizados = dto.model_dump(exclude_unset=True)

        for field, value in campos_actualizados.items():
            setattr(curso, field, value)

        db.session.commit()

        response_dto = CursoResponseDTO.model_validate(curso)
        return jsonify(response_dto.model_dump()), 200

    except ValidationError as e:
        logger.warning(f"Error de validación actualizando curso: {e.errors()}")
        return jsonify({"error": "Error de validación", "detalles": e.errors()}), 400

    except Exception as e:
        logger.error(f"Error interno actualizando curso: {e}")
        db.session.rollback()
        return jsonify({"error": "Error interno del servidor"}), 500


@api_v1_bp.route("/cursos/<int:curso_id>", methods=["DELETE"])
def delete_curso(curso_id: int):
    logger.info(f"DELETE /api/v1/cursos/{curso_id}")

    curso = Curso.query.get(curso_id)
    if curso is None:
        logger.warning(f"Curso {curso_id} no encontrado")
        return jsonify({"error": f"Curso {curso_id} no encontrado"}), 404

    try:
        db.session.delete(curso)
        db.session.commit()
        return jsonify({"message": f"Curso {curso_id} eliminado correctamente"}), 200

    except Exception as e:
        logger.error(f"Error interno borrando curso: {e}")
        db.session.rollback()
        return jsonify({"error": "Error interno del servidor"}), 500