from typing import List, Optional

from pydantic import BaseModel


class AgentRunRequest(BaseModel):
    """Dữ liệu yêu cầu đầu vào để kích hoạt Agent thực thi một prompt cùng danh sách action tùy chọn."""

    prompt: str
    action_names: Optional[List[str]] = None
    provider_name: Optional[str] = None
    system_prompt: Optional[str] = None
    prompt_name: Optional[str] = None
    task_id: Optional[str] = None
