from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class AgentRunResponse(BaseModel):
    """Kết quả cuối cùng và nhật ký thực thi trả về sau khi Agent hoàn tất một lượt chạy."""

    task_id: str
    provider_name: str
    success: bool
    output: str
    iterations: int
    executed_actions: List[Dict[str, Any]] = Field(default_factory=list)
    error: Optional[str] = None
