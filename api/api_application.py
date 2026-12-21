from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.agent_controller import AgentController
from api.config_controller import ConfigController
from api.provider_controller import ProviderController
from api.web_socket_controller import WebSocketController


class ApiApplication:
    """Assembles the FastAPI application and mounts all DI-injected controllers."""

    def __init__(
        self,
        config_controller: ConfigController,
        provider_controller: ProviderController,
        agent_controller: AgentController,
        web_socket_controller: WebSocketController,
    ) -> None:
        """
        Initializes the FastAPI application with injected controllers.

        Args:
            config_controller: REST controller for configuration endpoints.
            provider_controller: REST controller for AI provider endpoints.
            agent_controller: REST controller for agent execution endpoints.
            web_socket_controller: WebSocket controller for real-time event streaming.

        Returns:
            None.
        """
        self.app = FastAPI(
            title="KitterAgent Core API",
            version="1.0.0",
            description="Clean Architecture AI Agent Core with DI, Multi-Provider OpenAI API, and WebSocket.",
        )
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        self.app.include_router(config_controller.router)
        self.app.include_router(provider_controller.router)
        self.app.include_router(agent_controller.router)
        self.app.include_router(web_socket_controller.router)
