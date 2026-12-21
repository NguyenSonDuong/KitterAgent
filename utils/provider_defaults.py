from typing import Dict

from models.app_config import AppConfig
from models.provider_config import ProviderConfig
from models.provider_type import ProviderType
from models.server_config import ServerConfig


def get_default_base_url(provider_type: ProviderType) -> str:
    """
    Returns the default OpenAI-compatible base URL for a given provider type.

    Args:
        provider_type: The target AI provider type enum.

    Returns:
        The default base URL string for the provider.
    """
    defaults = {
        ProviderType.LOCAL: "http://127.0.0.1:1234/v1",
        ProviderType.OPENAI: "https://api.openai.com/v1",
        ProviderType.GEMINI: "https://generativelanguage.googleapis.com/v1beta/openai/",
        ProviderType.ANTHROPIC: "https://api.anthropic.com/v1/",
    }
    return defaults.get(provider_type, "https://api.openai.com/v1")


def get_default_headers(provider_type: ProviderType) -> Dict[str, str]:
    """
    Returns any provider-specific default HTTP headers required for OpenAI-compatible calls.

    Args:
        provider_type: The target AI provider type enum.

    Returns:
        A dictionary of default HTTP headers.
    """
    if provider_type == ProviderType.ANTHROPIC:
        return {"anthropic-version": "2023-06-01"}
    return {}


def build_default_app_config() -> AppConfig:
    """
    Creates the default AppConfig containing profiles for Local, OpenAI, Gemini, and Anthropic.

    Args:
        None.

    Returns:
        A populated default AppConfig instance.
    """
    return AppConfig(
        active_provider="local",
        max_agent_iterations=8,
        server=ServerConfig(host="127.0.0.1", port=8000, websocket_path="/ws"),
        providers={
            "local": ProviderConfig(
                provider_type=ProviderType.LOCAL,
                base_url=get_default_base_url(ProviderType.LOCAL),
                api_key="lm-studio",
                model="local-model",
                description="Local AI server (LM Studio / Ollama)",
            ),
            "openai": ProviderConfig(
                provider_type=ProviderType.OPENAI,
                base_url=get_default_base_url(ProviderType.OPENAI),
                api_key="",
                model="gpt-4o-mini",
                description="OpenAI Online API",
            ),
            "gemini": ProviderConfig(
                provider_type=ProviderType.GEMINI,
                base_url=get_default_base_url(ProviderType.GEMINI),
                api_key="",
                model="gemini-2.5-flash",
                description="Google Gemini via OpenAI-compatible endpoint",
            ),
            "anthropic": ProviderConfig(
                provider_type=ProviderType.ANTHROPIC,
                base_url=get_default_base_url(ProviderType.ANTHROPIC),
                api_key="",
                model="claude-3-5-sonnet-latest",
                extra_headers=get_default_headers(ProviderType.ANTHROPIC),
                description="Anthropic Claude via OpenAI-compatible endpoint",
            ),
        },
    )
