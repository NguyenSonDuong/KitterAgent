from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from utils.time_helper import utc_now_iso


class AgentRunRecord(BaseModel):
    """Bản ghi lịch sử một lượt chạy Agent được lưu trữ trong cơ sở dữ liệu SQLite."""

    task_id: str
    provider_name: str
    prompt: str
    success: bool
    output: str
    iterations: int
    executed_actions: List[Dict[str, Any]] = Field(default_factory=list)
    error: Optional[str] = None
    created_at: str = Field(default_factory=utc_now_iso)
