from typing import List, Optional

from pydantic import BaseModel, Field

from models.tool_call import ToolCall


class ChatMessage(BaseModel):
    """Đại diện cho một tin nhắn trong lịch sử hội thoại chuẩn OpenAI."""

    role: str
    content: Optional[str] = None
    tool_call_id: Optional[str] = None
    name: Optional[str] = None
    tool_calls: List[ToolCall] = Field(default_factory=list)
