from typing import Any, Dict, List, Optional

from interfaces.i_action import IAction
from interfaces.i_action_registry import IActionRegistry


class ActionRegistry(IActionRegistry):
    """Lưu trữ các IAction đã đăng ký và chuyển đổi chúng thành định dạng tool schema của OpenAI."""

    def __init__(self) -> None:
        """
        Khởi tạo bộ đăng ký action rỗng.

        Args:
            Không có.

        Returns:
            None.
        """
        self._actions: Dict[str, IAction] = {}

    def register(self, action: IAction) -> None:
        """
        Đăng ký một đối tượng action theo tên duy nhất của nó.

        Args:
            action: Thực thể triển khai IAction cần đăng ký.

        Returns:
            None.
        """
        self._actions[action.name] = action

    def get_action(self, name: str) -> Optional[IAction]:
        """
        Tìm kiếm một action đã đăng ký theo tên.

        Args:
            name: Tên định danh duy nhất của tool/action.

        Returns:
            Thực thể IAction tương ứng hoặc None nếu chưa được đăng ký.
        """
        return self._actions.get(name)

    def list_actions(self, names: Optional[List[str]] = None) -> List[IAction]:
        """
        Trả về toàn bộ các action đã đăng ký hoặc tập con khớp với danh sách tên truyền vào.

        Args:
            names: Danh sách tên action cần lọc (tùy chọn).

        Returns:
            Danh sách các thực thể IAction phù hợp.
        """
        if names is None:
            return list(self._actions.values())
        return [self._actions[n] for n in names if n in self._actions]

    def to_openai_tools(self, names: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """
        Chuyển đổi các action đã chọn thành danh sách định nghĩa tool chuẩn OpenAI Function Calling.

        Args:
            names: Danh sách tên action cần xuất schema (nếu bỏ trống sẽ lấy toàn bộ).

        Returns:
            Danh sách các dictionary theo định dạng tham số 'tools' của OpenAI.
        """
        selected = self.list_actions(names)
        return [
            {
                "type": "function",
                "function": {
                    "name": action.name,
                    "description": action.description,
                    "parameters": action.parameters_schema,
                },
            }
            for action in selected
        ]
