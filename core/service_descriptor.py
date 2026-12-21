from typing import Any, Optional, Type

from core.service_lifetime import ServiceLifetime


class ServiceDescriptor:
    """Mô tả thông tin đăng ký một service, ánh xạ từ interface trừu tượng sang class triển khai hoặc instance."""

    def __init__(
        self,
        service_type: Type[Any],
        implementation_type: Optional[Type[Any]] = None,
        lifetime: ServiceLifetime = ServiceLifetime.SINGLETON,
        instance: Optional[Any] = None,
    ) -> None:
        """
        Khởi tạo một bản mô tả đăng ký service.

        Args:
            service_type: Kiểu interface hoặc class cơ sở dùng làm khóa tra cứu.
            implementation_type: Class cụ thể sẽ được khởi tạo khi resolve.
            lifetime: Vòng đời của service (Singleton hoặc Transient).
            instance: Thực thể Singleton đã được tạo sẵn từ bên ngoài (tùy chọn).

        Returns:
            None.
        """
        self.service_type = service_type
        self.implementation_type = implementation_type or service_type
        self.lifetime = lifetime
        self.instance = instance
