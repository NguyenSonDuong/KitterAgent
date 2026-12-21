from fastapi import APIRouter

from interfaces.i_config_service import IConfigService
from models.app_config import AppConfig


class ConfigController:
    """REST controller exposing endpoints to read, update, and reload JSON configuration."""

    def __init__(self, config_service: IConfigService) -> None:
        """
        Initializes the ConfigController with an injected IConfigService.

        Args:
            config_service: Service managing JSON configuration persistence.

        Returns:
            None.
        """
        self._config_service = config_service
        self.router = APIRouter(prefix="/config", tags=["Configuration"])
        self.router.add_api_route("", self.get_config, methods=["GET"], response_model=AppConfig)
        self.router.add_api_route("", self.update_config, methods=["PUT"], response_model=AppConfig)
        self.router.add_api_route("/reload", self.reload_config, methods=["POST"], response_model=AppConfig)

    async def get_config(self) -> AppConfig:
        """
        Returns the current application configuration.

        Args:
            None.

        Returns:
            The active AppConfig object.
        """
        return self._config_service.get_config()

    async def update_config(self, payload: AppConfig) -> AppConfig:
        """
        Replaces and persists the application configuration to JSON.

        Args:
            payload: The updated AppConfig body.

        Returns:
            The persisted AppConfig object.
        """
        return self._config_service.update_config(payload)

    async def reload_config(self) -> AppConfig:
        """
        Reloads configuration from the JSON file on disk.

        Args:
            None.

        Returns:
            The freshly loaded AppConfig object.
        """
        return self._config_service.reload()
