from abc import ABC, abstractmethod
from typing import Any, Dict


class IAction(ABC):
    """Giao diện trừu tượng cho một Action/Tool có thể thực thi và cung cấp cho mô hình AI sử dụng."""

    @property
    @abstractmethod
    def name(self) -> str:
        """
        Tên định danh duy nhất của tool để mô hình AI gọi tới action này.

        Args:
            Không có.

        Returns:
            Chuỗi tên của action.
        """

    @property
    @abstractmethod
    def description(self) -> str:
        """
        Mô tả ngắn gọn giải thích khi nào và bằng cách nào AI nên sử dụng action này.

        Args:
            Không có.

        Returns:
            Chuỗi mô tả chức năng của action.
        """

    @property
    @abstractmethod
    def parameters_schema(self) -> Dict[str, Any]:
        """
        JSON Schema mô tả các tham số đầu vào kỳ vọng của action.

        Args:
            Không có.

        Returns:
            Dictionary theo chuẩn JSON Schema cho tham số function calling.
        """

    @abstractmethod
    async def execute(self, arguments: Dict[str, Any]) -> str:
        """
        Thực thi action với các tham số được truyền vào và trả về chuỗi kết quả quan sát.

        Args:
            arguments: Dictionary chứa các tham số được phân tích từ lời gọi tool của AI.

        Returns:
            Chuỗi kết quả hoặc thông báo phản hồi để gửi ngược lại cho mô hình AI.
        """
