from typing import List, Optional

from pydantic import BaseModel, Field

from models.tool_call import ToolCall


class AIResponse(BaseModel):
    """Phản hồi đã được chuẩn hóa từ AI provider sau khi hoàn thành lượt gọi chat completion."""

    content: Optional[str] = None
    tool_calls: List[ToolCall] = Field(default_factory=list)
    finish_reason: Optional[str] = None
    model: Optional[str] = None
