from typing import Optional

from action.calculate_expression_action import CalculateExpressionAction
from action.get_current_time_action import GetCurrentTimeAction
from agents.action_registry import ActionRegistry
from agents.agent_runner import AgentRunner
from api.agent_controller import AgentController
from api.api_application import ApiApplication
from api.config_controller import ConfigController
from api.provider_controller import ProviderController
from api.web_socket_controller import WebSocketController
from core.service_collection import ServiceCollection
from core.service_provider import ServiceProvider
from interfaces.i_action_registry import IActionRegistry
from interfaces.i_agent_runner import IAgentRunner
from interfaces.i_ai_provider_factory import IAIProviderFactory
from interfaces.i_config_service import IConfigService
from interfaces.i_data_storage_service import IDataStorageService
from interfaces.i_prompt_service import IPromptService
from interfaces.i_socket_notifier import ISocketNotifier
from services.ai_provider_factory import AIProviderFactory
from services.json_config_service import JsonConfigService
from services.prompt_service import PromptService
from services.sqlite_storage_service import SqliteStorageService
from services.web_socket_notifier import WebSocketNotifier


class Bootstrapper:
    """Cấu hình DI Container và đăng ký toàn bộ service, action và controller cho ứng dụng."""

    @staticmethod
    def build_provider(config_path: Optional[str] = None) -> ServiceProvider:
        """
        Đăng ký toàn bộ service cốt lõi, action và controller vào ServiceCollection.

        Args:
            config_path: Đường dẫn tùy chọn tới file cấu hình JSON.

        Returns:
            Thực thể ServiceProvider đã cấu hình sẵn sàng phân giải các thành phần.
        """
        services = ServiceCollection()

        services.add_singleton(
            IConfigService,
            instance=JsonConfigService(config_path=config_path),
        )
        services.add_singleton(ISocketNotifier, WebSocketNotifier)
        services.add_singleton(IPromptService, PromptService)
        services.add_singleton(IDataStorageService, SqliteStorageService)
        services.add_singleton(IAIProviderFactory, AIProviderFactory)
        services.add_singleton(IActionRegistry, ActionRegistry)
        services.add_transient(IAgentRunner, AgentRunner)

        services.add_transient(GetCurrentTimeAction)
        services.add_transient(CalculateExpressionAction)

        services.add_singleton(ConfigController)
        services.add_singleton(ProviderController)
        services.add_singleton(AgentController)
        services.add_singleton(WebSocketController)
        services.add_singleton(ApiApplication)

        provider = services.build_service_provider()

        registry = provider.get_service(IActionRegistry)
        registry.register(provider.get_service(GetCurrentTimeAction))
        registry.register(provider.get_service(CalculateExpressionAction))

        return provider
