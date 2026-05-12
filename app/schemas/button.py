import uuid
from pydantic import BaseModel


class ButtonConfigResponse(BaseModel):
    button_id: uuid.UUID
    label: str
    video_url: str | None


class TriggerResponse(BaseModel):
    delivered: bool
    method: str  # "websocket" | "offline"
