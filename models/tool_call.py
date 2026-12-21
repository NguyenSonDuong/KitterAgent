from typing import Any, Dict

from pydantic import BaseModel, Field


class ToolCall(BaseModel):
    """Đại diện cho một yêu cầu gọi tool/action do mô hình AI trả về."""

    id: str
    name: str
    arguments: Dict[str, Any] = Field(default_factory=dict)
