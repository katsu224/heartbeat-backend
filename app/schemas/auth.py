import uuid
from pydantic import BaseModel, Field


class CreateUserRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=50, examples=["Ana"])


class CreateUserResponse(BaseModel):
    user_id: uuid.UUID
    auth_token: str
    pairing_code: str
    name: str


class JoinCoupleRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=50, examples=["Luis"])
    pairing_code: str = Field(..., min_length=6, max_length=6, examples=["LUNA42"])


class JoinCoupleResponse(BaseModel):
    user_id: uuid.UUID
    auth_token: str
    couple_id: uuid.UUID
    partner_name: str
    name: str


class RefreshFcmRequest(BaseModel):
    fcm_token: str


class RefreshFcmResponse(BaseModel):
    ok: bool
