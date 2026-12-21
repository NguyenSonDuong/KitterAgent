import inspect
from typing import Any, Dict, Set, Type, TypeVar, get_type_hints

from core.container_exception import ContainerException
from core.service_descriptor import ServiceDescriptor
from core.service_lifetime import ServiceLifetime

TService = TypeVar("TService")


class ServiceProvider:
    """Phân giải các service đã đăng ký và tự động inject các dependency qua hàm khởi tạo __init__."""

    def __init__(self, descriptors: Dict[Type[Any], ServiceDescriptor]) -> None:
        """
        Khởi tạo ServiceProvider với danh sách các ServiceDescriptor.

        Args:
            descriptors: Ánh xạ từ kiểu service sang đối tượng ServiceDescriptor tương ứng.

        Returns:
            None.
        """
        self._descriptors = descriptors
        self._singletons: Dict[Type[Any], Any] = {}
        for service_type, descriptor in descriptors.items():
            if descriptor.instance is not None:
                self._singletons[service_type] = descriptor.instance

    def get_service(self, service_type: Type[TService]) -> TService:
        """
        Phân giải và trả về một thực thể của kiểu service được yêu cầu.

        Args:
            service_type: Kiểu interface hoặc class cần lấy từ DI Container.

        Returns:
            Thực thể triển khai kiểu service_type được yêu cầu.
        """
        return self._resolve(service_type, set())

    def _resolve(self, service_type: Type[TService], resolving: Set[Type[Any]]) -> TService:
        """
        Đệ quy phân giải một service cùng toàn bộ các dependency trong constructor của nó.

        Args:
            service_type: Kiểu mục tiêu cần phân giải.
            resolving: Tập hợp các kiểu đang nằm trong chuỗi đệ quy để phát hiện vòng lặp phụ thuộc.

        Returns:
            Thực thể service đã được khởi tạo hoặc lấy từ cache Singleton.
        """
        if service_type not in self._descriptors:
            raise ContainerException(f"Service '{service_type.__name__}' is not registered.")

        descriptor = self._descriptors[service_type]
        if descriptor.lifetime == ServiceLifetime.SINGLETON and service_type in self._singletons:
            return self._singletons[service_type]

        if service_type in resolving:
            raise ContainerException(
                f"Circular dependency detected while resolving '{service_type.__name__}'."
            )

        resolving.add(service_type)
        try:
            instance = self._instantiate(descriptor.implementation_type, resolving)
        finally:
            resolving.discard(service_type)

        if descriptor.lifetime == ServiceLifetime.SINGLETON:
            self._singletons[service_type] = instance

        return instance

    def _instantiate(self, implementation_type: Type[Any], resolving: Set[Type[Any]]) -> Any:
        """
        Khởi tạo một class cụ thể bằng cách đọc type hints trong __init__ và tự động inject dependency.

        Args:
            implementation_type: Class cụ thể cần tạo thực thể mới.
            resolving: Tập hợp các kiểu đang trong quá trình phân giải đệ quy.

        Returns:
            Thực thể mới của implementation_type đã được truyền đủ tham số phụ thuộc.
        """
        init_method = implementation_type.__init__
        if init_method is object.__init__:
            return implementation_type()

        signature = inspect.signature(init_method)
        type_hints = get_type_hints(init_method)
        kwargs: Dict[str, Any] = {}

        for param_name, param in signature.parameters.items():
            if param_name in ("self", "args", "kwargs"):
                continue
            param_type = type_hints.get(param_name)
            if param_type is not None and param_type in self._descriptors:
                kwargs[param_name] = self._resolve(param_type, resolving)
            elif param.default is not inspect.Parameter.empty:
                kwargs[param_name] = param.default
            else:
                raise ContainerException(
                    f"Cannot resolve parameter '{param_name}' for '{implementation_type.__name__}'."
                )

        return implementation_type(**kwargs)
