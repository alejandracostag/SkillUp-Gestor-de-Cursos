
# SkillUp · Gestor de cursos

Aplicación web para la gestión de cursos de formación online de diferentes categorías, con autenticación de usuarios, control de acceso por roles, subida de imágenes y una API REST documentada con OpenAPI. La aplicación integra un servicio externo de recomendación bibliográfica mediante Open Library.

Proyecto de la asignatura Tecnologías Web (Grado en Ingeniería y Sistemas de Datos, ETSIT-UPM), desarrollado de forma incremental a lo largo de cinco prácticas.

## Qué hace

### Aplicación web

- Creación, consulta, edición y eliminación de cursos (CRUD).
- Búsqueda de cursos por nombre, filtrado por categoría, nivel y duración, y ordenación por precio.
- Consulta de información detallada de cada curso: categoría, nivel, duración, precio y disponibilidad de certificado.
- Registro, inicio y cierre de sesión. Las contraseñas se almacenan mediante hash utilizando Werkzeug.
- Control de acceso por roles: los administradores pueden gestionar todos los cursos y usuarios, mientras que los usuarios normales solo pueden gestionar sus propios cursos.
- Subida de imágenes asociadas a los cursos, con validación de extensión (PNG, JPG, JPEG y WEBP) y tamaño máximo de 5 MB.
- Generación de nombres únicos mediante UUID y creación de miniaturas con Pillow.
- Gestión de los archivos asociados al eliminar o modificar un curso.
- Página principal con categorías, cursos destacados y tarjetas interactivas.
- Página de presentación de profesores.
- Páginas de error 403, 404 y 500 personalizadas.

### API REST (`/api/v1`)

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/v1/cursos` | Obtiene el listado de cursos |
| GET | `/api/v1/cursos/{id}` | Devuelve un curso e incluye recomendaciones bibliográficas obtenidas de Open Library |
| POST | `/api/v1/cursos` | Crea un nuevo curso |
| PUT | `/api/v1/cursos/{id}` | Actualiza los datos de un curso |
| DELETE | `/api/v1/cursos/{id}` | Elimina un curso |

Las entradas y salidas de la API se gestionan mediante DTOs de Pydantic, con validación de datos y tratamiento de errores mediante códigos de estado HTTP.

Las peticiones y los errores se registran mediante logging, tanto en consola como en el fichero `api.log`.

La documentación interactiva (Swagger UI) se genera mediante Flasgger a partir de la especificación `app/openapi.yaml`.

### Integración con Open Library

La aplicación incorpora un servicio de recomendación de libros relacionados con los cursos mediante una API externa.

- Peticiones HTTP asíncronas mediante HTTPX.
- Búsqueda de libros a partir del nombre del curso.
- Búsqueda alternativa basada en la categoría del curso.
- Procesamiento y normalización de los datos recibidos.
- Almacenamiento temporal de los resultados en caché durante 10 minutos mediante aiocache.
- Gestión de errores de comunicación con el servicio externo.

## Cómo se construyó

| Práctica | Qué se añadió |
|----------|---------------|
| 1 | Maquetación estática mediante HTML y CSS, diseño de la página principal, categorías y profesores |
| 2 | Flask, plantillas Jinja2, blueprints, rutas, formularios y operaciones CRUD |
| 3 | Subida de imágenes, validación de archivos y generación de miniaturas mediante Pillow |
| 4 | Base de datos MySQL con SQLAlchemy, migraciones con Alembic, seeders, autenticación y control de acceso por roles |
| 5 | API REST con OpenAPI, DTOs de Pydantic, logging, cliente asíncrono e integración con Open Library |

## Estructura

```text
SkillUp/
├── app/
│   ├── app.py              Configuración y registro de blueprints
│   ├── access_control.py   Control de sesión y permisos por rol
│   ├── database.py         Instancia de SQLAlchemy
│   ├── handle_files.py     Gestión de imágenes y miniaturas
│   ├── logger.py           Configuración de logging
│   ├── methodOverride.py   Métodos HTTP PUT y DELETE en formularios
│   ├── blueprints/         Rutas de la aplicación y API REST
│   ├── models/             Modelos, migraciones y seeders
│   ├── dto/                DTOs de Pydantic
│   ├── services/           Servicio asíncrono de Open Library
│   ├── templates/          Plantillas HTML y Jinja2
│   ├── public/             Estilos CSS, imágenes y fuentes
│   ├── assets/             Imágenes subidas y miniaturas
│   └── openapi.yaml        Especificación de la API REST
├── client/
│   └── client.py           Cliente asíncrono de la API
├── .gitignore
├── requirements.txt
└── README.md
```

## Tecnologías

Python · Flask · SQLAlchemy · Flask-SQLAlchemy · MySQL · Alembic · Flask-Migrate · Pydantic · Flasgger · OpenAPI 3 · HTTPX · Asyncio · aiocache · Pillow · Werkzeug · Jinja2 · HTML5 · CSS3

## Cómo ejecutarlo

Se necesita Python 3 y un servidor MySQL instalado y en funcionamiento. Todos los comandos se ejecutan desde la raíz del repositorio.

### 1. Clonar o descargar el repositorio

```bash
git clone https://github.com/alejandracostag/skillup-flask.git
cd skillup-flask
```

### 2. Crear un entorno virtual

```bash
python -m venv env
```

Activar el entorno virtual:

Windows:

```powershell
.\env\Scripts\activate
```

Linux o macOS:

```bash
source env/bin/activate
```

### 3. Instalar las dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar la base de datos

Abrir el archivo `app/app.py` y sustituir `YOUR_PASSWORD` por la contraseña del servidor MySQL local.

```python
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+mysqlconnector://root:YOUR_PASSWORD@localhost/SKILLUP"
```

Si se utiliza un usuario diferente de `root`, también será necesario modificarlo.

La aplicación crea automáticamente la base de datos `SKILLUP` y sus tablas si no existen, siempre que el usuario de MySQL disponga de los permisos necesarios.

La clave secreta de Flask puede personalizarse mediante la variable de entorno `SECRET_KEY`. La clave por defecto está destinada exclusivamente al desarrollo local.

### 5. Cargar los datos de ejemplo

```bash
flask --app app/app.py seed
```

Este comando ejecuta los seeders para cargar los usuarios y cursos iniciales de la aplicación.

### 6. Arrancar la aplicación

```bash
flask --app app/app.py run
```

Abrir en el navegador:

- Aplicación web: [http://localhost:5000](http://localhost:5000)
- Documentación de la API REST: [http://localhost:5000/apidocs/](http://localhost:5000/apidocs/)

### 7. Ejecutar el cliente de la API

Con la aplicación en funcionamiento, abrir una nueva terminal, activar el entorno virtual y ejecutar:

```bash
python client/client.py
```

El cliente permite realizar peticiones HTTP asíncronas a la API REST para probar las operaciones de gestión de cursos.

## Posibles mejoras

- Proteger los endpoints de la API REST mediante autenticación con tokens JWT.
- Gestionar las credenciales de MySQL mediante variables de entorno.
- Incorporar protección CSRF en los formularios.
- Añadir pruebas automatizadas mediante pytest.
- Implementar paginación en el catálogo de cursos.
- Dockerizar la aplicación y la base de datos mediante Docker Compose.
- Incorporar un sistema de inscripción en cursos y seguimiento del progreso de aprendizaje.
- Añadir valoraciones y recomendaciones personalizadas de cursos.

## Imágenes

Las imágenes y fotografías utilizadas en la plataforma tienen fines exclusivamente docentes. Sus derechos pertenecen a sus respectivos propietarios.
