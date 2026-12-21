from pathlib import Path
from typing import Optional

from core.provider_exception import ProviderException
from interfaces.i_config_service import IConfigService
from models.app_config import AppConfig
from models.provider_config import ProviderConfig
from utils.json_helper import read_json_file, write_json_file
from utils.provider_defaults import build_default_app_config


class JsonConfigService(IConfigService):
    """Quản lý cấu hình ứng dụng được lưu trữ trong file JSON cục bộ."""

    def __init__(self, config_path: Optional[str] = None) -> None:
        """
        Khởi tạo service cấu hình JSON và đảm bảo file cấu hình luôn tồn tại.

        Args:
            config_path: Đường dẫn tùy chọn tới file JSON; mặc định là 'config.json'.

        Returns:
            None.
        """
        self._config_path = Path(config_path or "config.json")
        self._config = self._load_or_create()

    def get_config(self) -> AppConfig:
        """
        Lấy cấu hình ứng dụng hiện tại đang lưu trong bộ nhớ.

        Args:
            Không có.

        Returns:
            Thực thể AppConfig đang hoạt động.
        """
        return self._config

    def update_config(self, new_config: AppConfig) -> AppConfig:
        """
        Cập nhật cấu hình trong bộ nhớ và ghi đè xuống file JSON trên đĩa.

        Args:
            new_config: Thực thể AppConfig mới cần lưu trữ.

        Returns:
            Thực thể AppConfig sau khi đã lưu thành công.
        """
        write_json_file(self._config_path, new_config.model_dump(mode="json"))
        self._config = new_config
        return self._config

    def get_provider_config(self, provider_name: str) -> ProviderConfig:
        """
        Lấy hồ sơ cấu hình của một AI provider theo tên profile.

        Args:
            provider_name: Tên khóa của profile trong config.providers.

        Returns:
            Thực thể ProviderConfig tương ứng.
        """
        provider = self._config.providers.get(provider_name)
        if provider is None:
            raise ProviderException(f"Provider profile '{provider_name}' not found in configuration.")
        return provider

    def reload(self) -> AppConfig:
        """
        Đọc lại cấu hình từ đĩa và tự tạo mặc định nếu file bị thiếu.

        Args:
            Không có.

        Returns:
            Thực thể AppConfig vừa được tải lại.
        """
        self._config = self._load_or_create()
        return self._config

    def _load_or_create(self) -> AppConfig:
        """
        Tải cấu hình từ file JSON trên đĩa hoặc tạo file mặc định nếu chưa tồn tại.

        Args:
            Không có.

        Returns:
            Thực thể AppConfig đã tải hoặc mới được khởi tạo mặc định.
        """
        if not self._config_path.exists():
            default_config = build_default_app_config()
            write_json_file(self._config_path, default_config.model_dump(mode="json"))
            return default_config

        raw_data = read_json_file(self._config_path)
        return AppConfig.model_validate(raw_data)
