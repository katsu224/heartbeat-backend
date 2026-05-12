import random
import string

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.models.couple import Couple
from app.schemas.auth import (
    CreateUserRequest, CreateUserResponse,
    JoinCoupleRequest, JoinCoupleResponse,
    RefreshFcmRequest, RefreshFcmResponse,
)
from app.services.auth_service import create_token, get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])


def generate_pairing_code() -> str:
    """Genera un código de 6 caracteres alfanuméricos en mayúsculas."""
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=6))


@router.post("/create-user", response_model=CreateUserResponse)
async def create_user(body: CreateUserRequest, db: AsyncSession = Depends(get_db)):
    """
    Registra a Usuario A y genera un código de pareja de 6 caracteres.
    """
    # Generar código único
    for _ in range(10):  # máximo 10 intentos
        code = generate_pairing_code()
        existing = await db.execute(
            select(Couple).where(Couple.pairing_code == code)
        )
        if not existing.scalar_one_or_none():
            break
    else:
        raise HTTPException(status_code=500, detail="No se pudo generar un código único")

    # Crear usuario
    user = User(name=body.name, auth_token="temp")
    db.add(user)
    await db.flush()  # Para obtener user_id antes del commit

    # Generar JWT con el user_id real
    token = create_token(user.user_id)
    user.auth_token = token

    # Crear registro de pareja (incompleto, esperando a Usuario B)
    couple = Couple(
        pairing_code=code,
        user_a_id=user.user_id,
        is_complete=False,
    )
    db.add(couple)
    await db.commit()

    return CreateUserResponse(
        user_id=user.user_id,
        auth_token=token,
        pairing_code=code,
        name=user.name,
    )


@router.post("/join-couple", response_model=JoinCoupleResponse)
async def join_couple(body: JoinCoupleRequest, db: AsyncSession = Depends(get_db)):
    """
    Registra a Usuario B y lo vincula con Usuario A mediante el código.
    """
    # Buscar la pareja por código
    result = await db.execute(
        select(Couple).where(Couple.pairing_code == body.pairing_code.upper())
    )
    couple = result.scalar_one_or_none()

    if not couple:
        raise HTTPException(status_code=404, detail="Código de pareja no encontrado")
    if couple.is_complete:
        raise HTTPException(status_code=400, detail="Este código ya fue usado")

    # Obtener nombre de Usuario A
    result_a = await db.execute(select(User).where(User.user_id == couple.user_a_id))
    user_a = result_a.scalar_one_or_none()

    # Crear Usuario B
    user_b = User(name=body.name, auth_token="temp")
    db.add(user_b)
    await db.flush()

    token = create_token(user_b.user_id)
    user_b.auth_token = token

    # Completar la pareja
    couple.user_b_id = user_b.user_id
    couple.is_complete = True

    await db.commit()

    return JoinCoupleResponse(
        user_id=user_b.user_id,
        auth_token=token,
        couple_id=couple.couple_id,
        partner_name=user_a.name if user_a else "Tu pareja",
        name=user_b.name,
    )


@router.post("/refresh-fcm", response_model=RefreshFcmResponse)
async def refresh_fcm(
    body: RefreshFcmRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Actualiza el FCM token del usuario (opcional, para fallback)."""
    current_user.fcm_token = body.fcm_token
    await db.commit()
    return RefreshFcmResponse(ok=True)
