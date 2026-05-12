import logging
from fastapi import WebSocket

logger = logging.getLogger(__name__)


class ConnectionManager:
    """
    Gestor de conexiones WebSocket en memoria.
    Mapea user_id (str) → WebSocket activo.
    """

    def __init__(self):
        self._connections: dict[str, WebSocket] = {}

    async def connect(self, user_id: str, websocket: WebSocket):
        await websocket.accept()
        # Si ya hay una conexión previa del mismo usuario, cerrarla
        if user_id in self._connections:
            try:
                await self._connections[user_id].close(code=1001)
            except Exception:
                pass
        self._connections[user_id] = websocket
        logger.info(f"WS conectado: {user_id} — Total: {len(self._connections)}")

    def disconnect(self, user_id: str):
        self._connections.pop(user_id, None)
        logger.info(f"WS desconectado: {user_id} — Total: {len(self._connections)}")

    def is_connected(self, user_id: str) -> bool:
        return user_id in self._connections

    async def send_to_user(self, user_id: str, message: dict) -> bool:
        """Envía un mensaje JSON al usuario. Devuelve True si tuvo éxito."""
        ws = self._connections.get(user_id)
        if not ws:
            return False
        try:
            await ws.send_json(message)
            return True
        except Exception as e:
            logger.warning(f"Error enviando a {user_id}: {e}")
            self.disconnect(user_id)
            return False

    def active_count(self) -> int:
        return len(self._connections)


# Singleton — una sola instancia para toda la app
manager = ConnectionManager()
