from abc import ABC, abstractmethod

from models.app_config import AppConfig
from models.provider_config import ProviderConfig


class IConfigService(ABC):
    """Giao diện trừu tượng cho việc tải, đọc và lưu trữ cấu hình ứng dụng dạng JSON."""

    @abstractmethod
    def get_config(self) -> AppConfig:
        """
        Lấy cấu hình ứng dụng hiện tại.

        Args:
            Không có.

        Returns:
            Thực thể AppConfig đang hoạt động.
        """

    @abstractmethod
    def update_config(self, new_config: AppConfig) -> AppConfig:
        """
        Cập nhật và lưu toàn bộ cấu hình ứng dụng xuống file JSON.

        Args:
            new_config: Đối tượng AppConfig mới cần lưu.

        Returns:
            Thực thể AppConfig sau khi đã lưu.
        """

    @abstractmethod
    def get_provider_config(self, provider_name: str) -> ProviderConfig:
        """
        Lấy cấu hình của một AI provider theo tên profile.

        Args:
            provider_name: Tên khóa của profile provider trong cấu hình.

        Returns:
            Thực thể ProviderConfig tương ứng.
        """

    @abstractmethod
    def reload(self) -> AppConfig:
        """
        Đọc lại cấu hình từ file JSON trên đĩa.

        Args:
            Không có.

        Returns:
            Thực thể AppConfig vừa được tải lại.
        """
