import uuid
from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.models.user import User
from app.models.couple import Couple

bearer_scheme = HTTPBearer()


def create_token(user_id: uuid.UUID) -> str:
    expire = datetime.now(timezone.utc) + timedelta(days=settings.JWT_EXPIRE_DAYS)
    payload = {
        "sub": str(user_id),
        "exp": expire,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str) -> uuid.UUID:
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM]
        )
        user_id = payload.get("sub")
        if not user_id:
            raise ValueError("No sub")
        return uuid.UUID(user_id)
    except (JWTError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
        )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    user_id = decode_token(credentials.credentials)
    result = await db.execute(select(User).where(User.user_id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=401, detail="Usuario no encontrado")
    return user


async def get_couple_for_user(user: User, db: AsyncSession) -> Couple:
    """Obtiene la pareja del usuario actual."""
    result = await db.execute(
        select(Couple).where(
            ((Couple.user_a_id == user.user_id) | (Couple.user_b_id == user.user_id))
            & (Couple.is_complete == True)
        )
    )
    couple = result.scalar_one_or_none()
    if not couple:
        raise HTTPException(
            status_code=400,
            detail="No tienes una pareja vinculada aún",
        )
    return couple


def get_partner_id(couple: Couple, user_id: uuid.UUID) -> uuid.UUID:
    """Dado un couple, devuelve el ID del otro usuario."""
    if couple.user_a_id == user_id:
        return couple.user_b_id
    return couple.user_a_id
