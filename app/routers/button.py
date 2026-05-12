from fastapi import APIRouter, Depends, UploadFile, File, Form, Request
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.models.button import Button
from app.schemas.button import ButtonConfigResponse
from app.services.auth_service import get_current_user, get_couple_for_user
from app.services.video_service import save_video

router = APIRouter(prefix="/button", tags=["button"])


def build_video_url(request: Request, couple_id: str) -> str:
    base = str(request.base_url).rstrip("/")
    return f"{base}/api/v1/videos/{couple_id}.mp4"


@router.post("/configure", response_model=ButtonConfigResponse)
async def configure_button(
    request: Request,
    label: str = Form(..., max_length=100),
    video: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Configura el botón: sube el video y guarda el label."""
    couple = await get_couple_for_user(current_user, db)
    couple_id_str = str(couple.couple_id)

    # Guardar video en disco
    filepath = await save_video(video, couple_id_str)
    video_url = build_video_url(request, couple_id_str)

    # Buscar botón existente o crear uno nuevo
    result = await db.execute(
        select(Button).where(Button.couple_id == couple.couple_id)
    )
    button = result.scalar_one_or_none()

    if button:
        button.label = label
        button.video_path = filepath
        button.video_url = video_url
        button.owner_user_id = current_user.user_id
    else:
        button = Button(
            couple_id=couple.couple_id,
            owner_user_id=current_user.user_id,
            label=label,
            video_path=filepath,
            video_url=video_url,
        )
        db.add(button)

    await db.commit()

    return ButtonConfigResponse(
        button_id=button.button_id,
        label=button.label,
        video_url=button.video_url,
    )


@router.get("/config", response_model=ButtonConfigResponse)
async def get_button_config(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Devuelve la configuración actual del botón de la pareja."""
    couple = await get_couple_for_user(current_user, db)

    result = await db.execute(
        select(Button).where(Button.couple_id == couple.couple_id)
    )
    button = result.scalar_one_or_none()

    if not button:
        return ButtonConfigResponse(
            button_id=couple.couple_id,  # placeholder
            label="💞 Enviar señal",
            video_url=None,
        )

    return ButtonConfigResponse(
        button_id=button.button_id,
        label=button.label,
        video_url=button.video_url,
    )
