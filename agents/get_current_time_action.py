from typing import Any, Dict

from interfaces.i_action import IAction
from interfaces.i_socket_notifier import ISocketNotifier
from utils.time_helper import utc_now_iso


class GetCurrentTimeAction(IAction):
    """Action mẫu trả về thời gian UTC hiện tại và phát log tiến trình qua Socket."""

    def __init__(self, socket_notifier: ISocketNotifier) -> None:
        """
        Khởi tạo action với ISocketNotifier được inject qua DI.

        Args:
            socket_notifier: Service dùng để phát log hoạt động của action qua WebSocket.

        Returns:
            None.
        """
        self._socket_notifier = socket_notifier

    @property
    def name(self) -> str:
        """
        Trả về tên định danh duy nhất của tool lấy thời gian hiện tại.

        Args:
            Không có.

        Returns:
            Chuỗi tên action.
        """
        return "get_current_time"

    @property
    def description(self) -> str:
        """
        Trả về mô tả giúp AI hiểu khi nào cần gọi action này.

        Args:
            Không có.

        Returns:
            Chuỗi mô tả chức năng của action.
        """
        return "Returns the current UTC date and time in ISO-8601 format."

    @property
    def parameters_schema(self) -> Dict[str, Any]:
        """
        Trả về JSON Schema mô tả các tham số đầu vào của action.

        Args:
            Không có.

        Returns:
            JSON Schema rỗng vì action này không yêu cầu tham số đầu vào.
        """
        return {
            "type": "object",
            "properties": {},
            "required": [],
        }

    async def execute(self, arguments: Dict[str, Any]) -> str:
        """
        Lấy thời gian UTC hiện tại và gửi thông báo tới các client WebSocket đang kết nối.

        Args:
            arguments: Dictionary tham số đầu vào (không sử dụng trong action này).

        Returns:
            Chuỗi thời gian UTC theo chuẩn ISO-8601.
        """
        now_iso = utc_now_iso()
        await self._socket_notifier.emit(
            event_type="action.log",
            message=f"GetCurrentTimeAction resolved UTC time: {now_iso}",
            source=self.name,
            data={"utc_time": now_iso},
        )
        return now_iso
