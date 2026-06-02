"""Guardado de imágenes subidas en la creación de productos."""
import os
import shutil
import uuid

from fastapi import UploadFile

UPLOAD_DIR = "uploads"


def save_upload(file: UploadFile, base_url: str) -> str:
    """
    Guarda el archivo subido en ./uploads con un nombre único y devuelve su URL
    absoluta (p. ej. http://localhost:3000/uploads/<archivo>), que es lo que el
    frontend usa como `imagen`.
    """
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    ext = os.path.splitext(file.filename or "")[1]
    name = f"{uuid.uuid4().hex}{ext}"
    dest = os.path.join(UPLOAD_DIR, name)
    with open(dest, "wb") as out:
        shutil.copyfileobj(file.file, out)
    # base_url ya termina en "/".
    return f"{base_url}uploads/{name}"
