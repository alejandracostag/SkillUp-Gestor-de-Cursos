import httpx
from aiocache import cached, Cache
from aiocache.serializers import JsonSerializer
from logger import logger


def _normalize_books(docs: list[dict]) -> list[dict]:
    books = []

    for book in docs[:5]:
        books.append({
            "title": book.get("title"),
            "author_name": book.get("author_name", [None])[0] if book.get("author_name") else None,
            "first_publish_year": book.get("first_publish_year"),
            "edition_count": book.get("edition_count"),
            "cover_id": book.get("cover_i"),
            "openlibrary_key": book.get("key")
        })

    return books


@cached(ttl=600, cache=Cache.MEMORY, serializer=JsonSerializer())
async def search_books_by_title(title: str) -> list[dict]:
    """
    Busca libros por título exacto/aproximado.
    TTL = 600 segundos = 10 minutos.
    """
    url = "https://openlibrary.org/search.json"
    params = {
        "title": title,
        "limit": 5
    }

    logger.info(f"Consultando Open Library por título='{title}'")

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()

        docs = data.get("docs", [])
        books = _normalize_books(docs)

        logger.info(f"Open Library devolvió {len(books)} libros por título")
        return books

    except httpx.HTTPStatusError as e:
        logger.error(f"Error HTTP consultando Open Library por título: {e.response.status_code}")
        return []

    except httpx.RequestError as e:
        logger.error(f"Error de red consultando Open Library por título: {e}")
        return []


@cached(ttl=600, cache=Cache.MEMORY, serializer=JsonSerializer())
async def search_books_for_course(query: str) -> list[dict]:
    """
    Busca libros usando búsqueda general.
    TTL = 600 segundos = 10 minutos.
    """
    url = "https://openlibrary.org/search.json"
    params = {
        "q": query,
        "limit": 5
    }

    logger.info(f"Consultando Open Library para query='{query}'")

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()

        docs = data.get("docs", [])
        books = _normalize_books(docs)

        logger.info(f"Open Library devolvió {len(books)} libros para query general")
        return books

    except httpx.HTTPStatusError as e:
        logger.error(f"Error HTTP consultando Open Library: {e.response.status_code}")
        return []

    except httpx.RequestError as e:
        logger.error(f"Error de red consultando Open Library: {e}")
        return []