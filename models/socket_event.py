from typing import Any, Dict, Optional

from pydantic import BaseModel, Field

from utils.time_helper import utc_now_iso


class SocketEvent(BaseModel):
    """Gói dữ liệu sự kiện chuẩn hóa được phát theo thời gian thực qua WebSocket."""

    event_type: str
    message: str
    source: str = "system"
    data: Dict[str, Any] = Field(default_factory=dict)
    timestamp: str = Field(default_factory=utc_now_iso)
    task_id: Optional[str] = None
