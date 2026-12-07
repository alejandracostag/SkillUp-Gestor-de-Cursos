import asyncio
import httpx

URL_BASE = "http://127.0.0.1:5000"
URL_BASE_API = f"{URL_BASE}/api/v1"
CURSOS_URL = f"{URL_BASE_API}/cursos"


async def get_cursos():
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(CURSOS_URL)
            response.raise_for_status()
            print("GET ALL OK")
            print(response.json())
            return response.json()
        except httpx.HTTPStatusError as exc:
            print(f"Error HTTP al listar cursos: {exc.response.status_code}")
            try:
                print(exc.response.json())
            except Exception:
                print(exc.response.text)
        except httpx.RequestError as exc:
            print(f"Error de red al listar cursos: {exc}")


async def get_curso_by_id(curso_id: int):
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(f"{CURSOS_URL}/{curso_id}")
            response.raise_for_status()
            print(f"GET BY ID OK ({curso_id})")
            print(response.json())
            return response.json()
        except httpx.HTTPStatusError as exc:
            print(f"Error HTTP al obtener curso {curso_id}: {exc.response.status_code}")
            try:
                print(exc.response.json())
            except Exception:
                print(exc.response.text)
        except httpx.RequestError as exc:
            print(f"Error de red al obtener curso {curso_id}: {exc}")


async def create_curso(payload: dict):
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.post(CURSOS_URL, json=payload)
            response.raise_for_status()
            print("POST OK")
            print(response.json())
            return response.json()
        except httpx.HTTPStatusError as exc:
            print(f"Error HTTP al crear curso: {exc.response.status_code}")
            try:
                print(exc.response.json())
            except Exception:
                print(exc.response.text)
        except httpx.RequestError as exc:
            print(f"Error de red al crear curso: {exc}")


async def update_curso(curso_id: int, payload: dict):
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.put(f"{CURSOS_URL}/{curso_id}", json=payload)
            response.raise_for_status()
            print(f"PUT OK ({curso_id})")
            print(response.json())
            return response.json()
        except httpx.HTTPStatusError as exc:
            print(f"Error HTTP al actualizar curso {curso_id}: {exc.response.status_code}")
            try:
                print(exc.response.json())
            except Exception:
                print(exc.response.text)
        except httpx.RequestError as exc:
            print(f"Error de red al actualizar curso {curso_id}: {exc}")


async def delete_curso(curso_id: int):
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.delete(f"{CURSOS_URL}/{curso_id}")
            response.raise_for_status()
            print(f"DELETE OK ({curso_id})")
            print(response.json())
            return response.json()
        except httpx.HTTPStatusError as exc:
            print(f"Error HTTP al borrar curso {curso_id}: {exc.response.status_code}")
            try:
                print(exc.response.json())
            except Exception:
                print(exc.response.text)
        except httpx.RequestError as exc:
            print(f"Error de red al borrar curso {curso_id}: {exc}")


async def main():
    print("--- Listando todos los cursos ---")
    cursos = await get_cursos()

    curso_existente_id = None
    if cursos and len(cursos) > 0:
        curso_existente_id = cursos[0]["id"]

    if curso_existente_id is not None:
        print("\n--- Consultando un curso existente ---")
        existing_curso = await get_curso_by_id(curso_existente_id)
    else:
        print("\nNo hay cursos existentes para probar GET by ID.")
        return

    print("\n--- Consultando un curso que no existe (prueba de error) ---")
    await get_curso_by_id(9999)

    if not existing_curso:
        print("\nNo se pudo obtener un curso existente, así que no se puede sacar un user_id válido.")
        return

    user_id = existing_curso.get("user_id")

    if not user_id:
        print("\nEl curso existente no tiene user_id, no se puede continuar.")
        return

    print(f"\n--- Usando user_id existente: {user_id} ---")

    print("\n--- Creando un curso nuevo ---")
    nuevo_curso = {
        "nombre": "Curso prueba API",
        "categoria": "fotografia",
        "nivel": "Basico",
        "duracion": 10,
        "precio": 20,
        "certificado": True,
        "user_id": user_id
    }

    created = await create_curso(nuevo_curso)

    if created and "id" in created:
        curso_id = created["id"]

        print("\n--- Consultando el curso recién creado ---")
        await get_curso_by_id(curso_id)

        print("\n--- Actualizando el curso recién creado ---")
        cambios = {
            "nombre": "Curso prueba API Actualizado",
            "nivel": "Intermedio",
            "precio": 25
        }
        await update_curso(curso_id, cambios)

        print("\n--- Borrando el curso creado ---")
        await delete_curso(curso_id)
    else:
        print("\nNo se pudo crear el curso, así que no se harán PUT ni DELETE.")


if __name__ == "__main__":
    asyncio.run(main())