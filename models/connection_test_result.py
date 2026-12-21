from typing import Optional

from pydantic import BaseModel


class ConnectionTestResult(BaseModel):
    """Kết quả kiểm tra kết nối và xác thực tới một AI provider."""

    provider_name: str
    provider_type: str
    model: str
    success: bool
    latency_ms: float
    message: str
    error: Optional[str] = None
