from pydantic import BaseModel


class ServerConfig(BaseModel):
    """Cấu hình máy chủ HTTP và WebSocket."""

    host: str = "127.0.0.1"
    port: int = 8000
    websocket_path: str = "/ws"
