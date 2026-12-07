from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class UserResponseDTO(BaseModel):
    id: str
    username: str
    email: str
    role: str

    model_config = ConfigDict(from_attributes=True)


class BookRecommendationDTO(BaseModel):
    title: str
    author_name: Optional[str] = None
    first_publish_year: Optional[int] = None
    edition_count: Optional[int] = None
    cover_id: Optional[int] = None
    openlibrary_key: Optional[str] = None


class CursoResponseDTO(BaseModel):
    id: int
    nombre: str
    categoria: str
    nivel: str
    duracion: int
    precio: int
    certificado: bool = False
    imagen: Optional[str] = Field(default=None, validation_alias="filename")
    user_id: str
    user: Optional[UserResponseDTO] = None
    recommended_books: Optional[list[BookRecommendationDTO]] = None

    model_config = ConfigDict(from_attributes=True)


class NewCursoDTO(BaseModel):
    nombre: str
    categoria: str
    nivel: str
    duracion: int
    precio: int
    certificado: bool = False
    user_id: str

    model_config = ConfigDict(extra="forbid")


class EditCursoDTO(BaseModel):
    nombre: Optional[str] = None
    categoria: Optional[str] = None
    nivel: Optional[str] = None
    duracion: Optional[int] = None
    precio: Optional[int] = None
    certificado: Optional[bool] = None

    model_config = ConfigDict(extra="forbid")