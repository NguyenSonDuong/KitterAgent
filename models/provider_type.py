from enum import Enum


class ProviderType(str, Enum):
    """Các loại nhà cung cấp AI được hỗ trợ thông qua chuẩn API tương thích OpenAI."""

    LOCAL = "local"
    OPENAI = "openai"
    GEMINI = "gemini"
    ANTHROPIC = "anthropic"
