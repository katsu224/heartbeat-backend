from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.models.button import Button
from app.schemas.button import TriggerResponse
from app.services.auth_service import get_current_user, get_couple_for_user, get_partner_id
from app.services.connection_manager import manager

router = APIRouter(prefix="/trigger", tags=["trigger"])


@router.post("/send", response_model=TriggerResponse)
async def send_trigger(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Envía la señal al partner vía WebSocket.
    Si el partner no está conectado → responde 'offline'.
    """
    couple = await get_couple_for_user(current_user, db)
    partner_id = get_partner_id(couple, current_user.user_id)

    # Obtener configuración del botón
    result = await db.execute(
        select(Button).where(Button.couple_id == couple.couple_id)
    )
    button = result.scalar_one_or_none()

    message = {
        "type": "incoming_trigger",
        "video_url": button.video_url if button else None,
        "label": button.label if button else "💞",
        "sender_name": current_user.name,
    }

    delivered = await manager.send_to_user(str(partner_id), message)

    return TriggerResponse(
        delivered=delivered,
        method="websocket" if delivered else "offline",
    )
