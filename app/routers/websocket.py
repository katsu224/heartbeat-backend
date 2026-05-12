import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, status
from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.models.user import User
from app.models.couple import Couple
from app.models.button import Button
from app.services.auth_service import decode_token
from app.services.connection_manager import manager
from app.services.auth_service import get_partner_id

logger = logging.getLogger(__name__)

router = APIRouter(tags=["websocket"])


@router.websocket("/ws/{user_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    user_id: str,
    token: str = Query(...),
):
    """
    Conexión WebSocket persistente.
    URL: wss://dominio.com/ws/{user_id}?token={jwt}
    """
    # Validar token
    try:
        token_user_id = decode_token(token)
        if str(token_user_id) != user_id:
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return
    except Exception:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    # Conectar al manager
    await manager.connect(user_id, websocket)

    try:
        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type")

            if msg_type == "ping":
                await websocket.send_json({"type": "pong"})

            elif msg_type == "trigger":
                # El usuario envía la señal desde el WebSocket directamente
                async with AsyncSessionLocal() as db:
                    # Buscar pareja
                    result = await db.execute(
                        select(Couple).where(
                            (
                                (Couple.user_a_id == token_user_id)
                                | (Couple.user_b_id == token_user_id)
                            )
                            & (Couple.is_complete == True)
                        )
                    )
                    couple = result.scalar_one_or_none()

                    if not couple:
                        await websocket.send_json({
                            "type": "error",
                            "message": "No tienes una pareja vinculada",
                        })
                        continue

                    partner_id = get_partner_id(couple, token_user_id)

                    # Obtener botón configurado
                    result_b = await db.execute(
                        select(Button).where(Button.couple_id == couple.couple_id)
                    )
                    button = result_b.scalar_one_or_none()

                    # Obtener nombre del emisor
                    result_u = await db.execute(
                        select(User).where(User.user_id == token_user_id)
                    )
                    sender = result_u.scalar_one_or_none()

                    message = {
                        "type": "incoming_trigger",
                        "video_url": button.video_url if button else None,
                        "label": button.label if button else "💞",
                        "sender_name": sender.name if sender else "Tu pareja",
                    }

                    delivered = await manager.send_to_user(str(partner_id), message)
                    await websocket.send_json({
                        "type": "trigger_sent",
                        "delivered": delivered,
                    })

    except WebSocketDisconnect:
        manager.disconnect(user_id)
        logger.info(f"WS desconectado limpiamente: {user_id}")
    except Exception as e:
        logger.error(f"Error en WS {user_id}: {e}")
        manager.disconnect(user_id)
