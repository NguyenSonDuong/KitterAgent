from typing import Dict

from pydantic import BaseModel, Field

from models.provider_config import ProviderConfig
from models.server_config import ServerConfig


class AppConfig(BaseModel):
    """Cấu hình gốc của toàn bộ ứng dụng, được lưu trữ dưới dạng file JSON."""

    active_provider: str = "local"
    max_agent_iterations: int = 8
    prompts_dir: str = "prompts"
    database_path: str = "data/kitter_agent.db"
    server: ServerConfig = Field(default_factory=ServerConfig)
    providers: Dict[str, ProviderConfig] = Field(default_factory=dict)
