import os
import aiofiles
from fastapi import UploadFile, HTTPException

from app.config import settings

ALLOWED_CONTENT_TYPES = {"video/mp4", "video/mpeg"}
MAX_BYTES = settings.MAX_VIDEO_SIZE_MB * 1024 * 1024


async def save_video(file: UploadFile, couple_id: str) -> str:
    """
    Valida y guarda el video. Devuelve la ruta local donde fue guardado.
    Reemplaza cualquier video anterior de la misma pareja.
    """
    # Validar content-type
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Solo se aceptan archivos .mp4. Recibido: {file.content_type}",
        )

    # Leer el archivo en memoria para validar tamaño
    content = await file.read()
    if len(content) > MAX_BYTES:
        raise HTTPException(
            status_code=400,
            detail=f"El video excede el límite de {settings.MAX_VIDEO_SIZE_MB}MB",
        )

    # Asegurar que el directorio existe
    os.makedirs(settings.VIDEO_STORAGE_PATH, exist_ok=True)

    # Guardar con nombre fijo por pareja (sobreescribe el anterior)
    filename = f"{couple_id}.mp4"
    filepath = os.path.join(settings.VIDEO_STORAGE_PATH, filename)

    async with aiofiles.open(filepath, "wb") as f:
        await f.write(content)

    return filepath
