import os

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse

from app.config import settings
from app.models.user import User
from app.models.couple import Couple
from app.services.auth_service import get_current_user, get_couple_for_user
from app.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(tags=["files"])


@router.get("/videos/{filename}")
async def serve_video(
    filename: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Sirve el video de la pareja. Solo accesible por miembros de la pareja.
    El filename debe ser {couple_id}.mp4
    """
    couple = await get_couple_for_user(current_user, db)
    expected_filename = f"{couple.couple_id}.mp4"

    if filename != expected_filename:
        raise HTTPException(status_code=403, detail="No tienes acceso a este video")

    filepath = os.path.join(settings.VIDEO_STORAGE_PATH, filename)
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="Video no encontrado")

    return FileResponse(
        path=filepath,
        media_type="video/mp4",
        filename=filename,
    )
