from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from interfaces.i_action import IAction


class IActionRegistry(ABC):
    """Giao diện trừu tượng cho việc đăng ký, truy xuất và chuyển đổi action sang OpenAI tool schema."""

    @abstractmethod
    def register(self, action: IAction) -> None:
        """
        Đăng ký một thực thể IAction theo tên duy nhất của nó.

        Args:
            action: Thực thể action cần đăng ký vào hệ thống.

        Returns:
            None.
        """

    @abstractmethod
    def get_action(self, name: str) -> Optional[IAction]:
        """
        Lấy ra một action đã đăng ký theo tên.

        Args:
            name: Tên duy nhất của action cần tìm.

        Returns:
            Thực thể IAction tương ứng hoặc None nếu không tìm thấy.
        """

    @abstractmethod
    def list_actions(self, names: Optional[List[str]] = None) -> List[IAction]:
        """
        Liệt kê các action đã đăng ký, có thể lọc theo danh sách tên truyền vào.

        Args:
            names: Danh sách tên action cần lọc (tùy chọn).

        Returns:
            Danh sách các thực thể IAction phù hợp.
        """

    @abstractmethod
    def to_openai_tools(self, names: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """
        Chuyển đổi các action đã đăng ký thành danh sách định nghĩa tool tương thích chuẩn OpenAI.

        Args:
            names: Danh sách tên action cần đưa vào schema (tùy chọn).

        Returns:
            Danh sách các dictionary định nghĩa tool chuẩn OpenAI.
        """
