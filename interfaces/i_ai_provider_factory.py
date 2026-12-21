from abc import ABC, abstractmethod
from typing import Optional

from interfaces.i_ai_provider import IAIProvider
from models.connection_test_result import ConnectionTestResult


class IAIProviderFactory(ABC):
    """Giao diện trừu tượng cho Factory khởi tạo và kiểm tra kết nối các AI provider đã cấu hình."""

    @abstractmethod
    def create_provider(self, provider_name: Optional[str] = None) -> IAIProvider:
        """
        Khởi tạo một thực thể IAIProvider cho profile chỉ định hoặc provider đang kích hoạt mặc định.

        Args:
            provider_name: Tên profile provider tùy chọn; mặc định lấy theo active_provider trong cấu hình.

        Returns:
            Thực thể IAIProvider đã được khởi tạo sẵn sàng sử dụng.
        """

    @abstractmethod
    async def test_provider(self, provider_name: Optional[str] = None) -> ConnectionTestResult:
        """
        Thực hiện kiểm tra kết nối cho profile provider chỉ định hoặc provider mặc định.

        Args:
            provider_name: Tên profile provider tùy chọn; mặc định lấy theo active_provider trong cấu hình.

        Returns:
            Đối tượng ConnectionTestResult kèm thông tin độ trễ và trạng thái kết nối.
        """
