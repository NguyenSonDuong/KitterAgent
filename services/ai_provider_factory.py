from typing import Optional

from interfaces.i_ai_provider import IAIProvider
from interfaces.i_ai_provider_factory import IAIProviderFactory
from interfaces.i_config_service import IConfigService
from interfaces.i_socket_notifier import ISocketNotifier
from models.connection_test_result import ConnectionTestResult
from services.open_ai_compatible_provider import OpenAICompatibleProvider


class AIProviderFactory(IAIProviderFactory):
    """Factory đọc cấu hình từ IConfigService và khởi tạo các thực thể IAIProvider tương ứng."""

    def __init__(
        self,
        config_service: IConfigService,
        socket_notifier: ISocketNotifier,
    ) -> None:
        """
        Khởi tạo provider factory với service cấu hình và service thông báo Socket.

        Args:
            config_service: Service dùng để đọc hồ sơ cấu hình của các provider.
            socket_notifier: Service dùng để phát sự kiện trạng thái khi test kết nối provider.

        Returns:
            None.
        """
        self._config_service = config_service
        self._socket_notifier = socket_notifier

    def create_provider(self, provider_name: Optional[str] = None) -> IAIProvider:
        """
        Khởi tạo một IAIProvider cho profile chỉ định hoặc provider đang kích hoạt mặc định.

        Args:
            provider_name: Tên profile provider tùy chọn; mặc định lấy theo active_provider.

        Returns:
            Thực thể OpenAICompatibleProvider đã được cấu hình.
        """
        config = self._config_service.get_config()
        target_name = provider_name or config.active_provider
        provider_config = self._config_service.get_provider_config(target_name)
        return OpenAICompatibleProvider(provider_name=target_name, config=provider_config)

    async def test_provider(self, provider_name: Optional[str] = None) -> ConnectionTestResult:
        """
        Thực hiện kiểm tra kết nối tới provider và phát trạng thái real-time qua ISocketNotifier.

        Args:
            provider_name: Tên profile provider tùy chọn; mặc định lấy theo active_provider.

        Returns:
            Đối tượng ConnectionTestResult mô tả kết quả, độ trễ và lỗi nếu có.
        """
        config = self._config_service.get_config()
        target_name = provider_name or config.active_provider

        await self._socket_notifier.emit(
            event_type="provider.test.start",
            message=f"Testing connection to provider '{target_name}'...",
            source="provider_factory",
            data={"provider_name": target_name},
        )

        provider = self.create_provider(target_name)
        result = await provider.test_connection()

        await self._socket_notifier.emit(
            event_type="provider.test.result",
            message=f"Provider '{target_name}' test {'passed' if result.success else 'failed'}.",
            source="provider_factory",
            data=result.model_dump(mode="json"),
        )
        return result
