from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import json

app = FastAPI()
ARCHIVO = "books.json"


class Book(BaseModel):
    titulo: str = Field(default='Aquí el titulo', validate_default=True)
    autor: str = Field(default='Aquí el autor', validate_default=True)
    anio: int = Field(ge=-1500, le=2026)
    genero: str = Field(default='Aquí el género', validate_default=True)
    paginas: int = Field(ge=100, le=3000)


def leer():
    with open(ARCHIVO, encoding="utf-8") as f:
        return json.load(f)


def guardar(books):
    with open(ARCHIVO, "w", encoding="utf-8") as f:
        json.dump(books, f, indent=2, ensure_ascii=False)


@app.get("/")
def inicio():

    return {"mensaje": "Hola, FastAPI"}


@app.get("/books")
def listar():
    return leer()


@app.get("/books/search")
def buscar(autor: str):
    resultado = []
    for album in leer():
        if album["autor"] == autor:
            resultado.append(album)

    if resultado:
        return resultado

    raise HTTPException(
        status_code=404, detail="No tenemos libros de ese autor")


@app.post("/books")
def agregar(book: Book):
    books = leer()
    id_mas_alto = 0
    for a in books:
        if a["id"] > id_mas_alto:
            id_mas_alto = a["id"]

    nuevo = {
        "id": id_mas_alto + 1,
        "titulo": book.titulo,
        "autor": book.autor,
        "anio": book.anio,
        "genero": book.genero,
        "paginas": book.paginas,
    }
    for libro in books:
        if libro["titulo"] == nuevo["titulo"]:
            raise HTTPException(
                status_code=409, detail="Este libro ya se encuentra disponible")
    books.append(nuevo)
    guardar(books)
    return nuevo


@app.put("/books/{id}")
def editar(id: int, datos: Book):
    books = leer()
    for book in books:
        if book["id"] == id:
            book["titulo"] = datos.titulo
            book["autor"] = datos.autor
            book["anio"] = datos.anio
            book["genero"] = datos.genero
            book["paginas"] = datos.paginas
            guardar(books)
            return book
    raise HTTPException(status_code=404, detail="Ese libro no existe")


@app.delete("/books/{id}")
def borrar(id: int):
    books = leer()
    for book in books:
        if book["id"] == id:
            books.remove(book)
            guardar(books)
            return {"mensaje": "Libro borrado"}
    raise HTTPException(status_code=404, detail="Ese libro no existe")
