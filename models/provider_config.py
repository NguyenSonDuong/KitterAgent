from typing import Dict, Optional

from pydantic import BaseModel, Field

from models.provider_type import ProviderType


class ProviderConfig(BaseModel):
    """Hồ sơ cấu hình cho một AI provider tương thích chuẩn OpenAI."""

    provider_type: ProviderType
    base_url: str
    api_key: str = ""
    model: str
    temperature: float = 0.2
    timeout_seconds: float = 60.0
    extra_headers: Dict[str, str] = Field(default_factory=dict)
    description: Optional[str] = None
