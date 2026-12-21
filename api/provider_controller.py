from typing import Dict

from fastapi import APIRouter, HTTPException

from core.provider_exception import ProviderException
from interfaces.i_ai_provider_factory import IAIProviderFactory
from interfaces.i_config_service import IConfigService
from models.connection_test_result import ConnectionTestResult
from models.provider_config import ProviderConfig


class ProviderController:
    """REST controller for listing configured AI providers and testing connections."""

    def __init__(
        self,
        config_service: IConfigService,
        provider_factory: IAIProviderFactory,
    ) -> None:
        """
        Initializes the ProviderController with injected configuration and factory services.

        Args:
            config_service: Service providing configured provider profiles.
            provider_factory: Factory used to instantiate and test AI providers.

        Returns:
            None.
        """
        self._config_service = config_service
        self._provider_factory = provider_factory
        self.router = APIRouter(prefix="/providers", tags=["AI Providers"])
        self.router.add_api_route("", self.list_providers, methods=["GET"], response_model=Dict[str, ProviderConfig])
        self.router.add_api_route("/test", self.test_active_provider, methods=["POST"], response_model=ConnectionTestResult)
        self.router.add_api_route(
            "/{provider_name}/test",
            self.test_provider,
            methods=["POST"],
            response_model=ConnectionTestResult,
        )

    async def list_providers(self) -> Dict[str, ProviderConfig]:
        """
        Returns all configured AI provider profiles.

        Args:
            None.

        Returns:
            Dictionary mapping provider profile names to ProviderConfig objects.
        """
        return self._config_service.get_config().providers

    async def test_active_provider(self) -> ConnectionTestResult:
        """
        Tests connectivity to the currently active AI provider profile.

        Args:
            None.

        Returns:
            ConnectionTestResult with status, latency, and error details.
        """
        try:
            return await self._provider_factory.test_provider()
        except ProviderException as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    async def test_provider(self, provider_name: str) -> ConnectionTestResult:
        """
        Tests connectivity to a specific named AI provider profile.

        Args:
            provider_name: Profile name key in config.providers.

        Returns:
            ConnectionTestResult with status, latency, and error details.
        """
        try:
            return await self._provider_factory.test_provider(provider_name)
        except ProviderException as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
