from typing import Any, Dict, Optional, Type, TypeVar

from core.service_descriptor import ServiceDescriptor
from core.service_lifetime import ServiceLifetime
from core.service_provider import ServiceProvider

TService = TypeVar("TService")


class ServiceCollection:
    """Đăng ký các interface và class triển khai cho DI Container, tương tự IServiceCollection trong .NET."""

    def __init__(self) -> None:
        """
        Khởi tạo một bộ sưu tập đăng ký service rỗng.

        Args:
            Không có.

        Returns:
            None.
        """
        self._descriptors: Dict[Type[Any], ServiceDescriptor] = {}

    def add_singleton(
        self,
        service_type: Type[TService],
        implementation_type: Optional[Type[TService]] = None,
        instance: Optional[TService] = None,
    ) -> "ServiceCollection":
        """
        Đăng ký một service với vòng đời Singleton (dùng chung 1 thực thể duy nhất toàn hệ thống).

        Args:
            service_type: Kiểu interface hoặc class dùng làm khóa tra cứu.
            implementation_type: Class cụ thể sẽ được khởi tạo nếu không truyền sẵn instance.
            instance: Thực thể đã khởi tạo sẵn để tái sử dụng cho mọi lần resolve (tùy chọn).

        Returns:
            Chính đối tượng ServiceCollection hiện tại để hỗ trợ gọi chuỗi (chaining).
        """
        self._descriptors[service_type] = ServiceDescriptor(
            service_type=service_type,
            implementation_type=implementation_type,
            lifetime=ServiceLifetime.SINGLETON,
            instance=instance,
        )
        return self

    def add_transient(
        self,
        service_type: Type[TService],
        implementation_type: Optional[Type[TService]] = None,
    ) -> "ServiceCollection":
        """
        Đăng ký một service với vòng đời Transient (tạo thực thể mới ở mỗi lần resolve).

        Args:
            service_type: Kiểu interface hoặc class dùng làm khóa tra cứu.
            implementation_type: Class cụ thể sẽ được khởi tạo mỗi khi được yêu cầu.

        Returns:
            Chính đối tượng ServiceCollection hiện tại để hỗ trợ gọi chuỗi (chaining).
        """
        self._descriptors[service_type] = ServiceDescriptor(
            service_type=service_type,
            implementation_type=implementation_type,
            lifetime=ServiceLifetime.TRANSIENT,
        )
        return self

    def build_service_provider(self) -> ServiceProvider:
        """
        Xây dựng ServiceProvider từ toàn bộ các ServiceDescriptor đã đăng ký.

        Args:
            Không có.

        Returns:
            Thực thể ServiceProvider đã được cấu hình để phân giải các service.
        """
        return ServiceProvider(dict(self._descriptors))
