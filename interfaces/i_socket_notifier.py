from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

from fastapi import WebSocket


class ISocketNotifier(ABC):
    """Giao diện trừu tượng cho cơ chế phát thông báo WebSocket theo thời gian thực, có thể inject vào mọi tầng."""

    @abstractmethod
    async def connect(self, websocket: WebSocket, client_id: Optional[str] = None) -> str:
        """
        Chấp nhận và đăng ký một kết nối WebSocket từ client.

        Args:
            websocket: Thực thể kết nối WebSocket của FastAPI.
            client_id: Mã định danh client tùy chọn; hệ thống tự sinh nếu bỏ trống.

        Returns:
            Chuỗi mã định danh đã gán cho client.
        """

    @abstractmethod
    def disconnect(self, client_id: str) -> None:
        """
        Xóa một kết nối WebSocket client khỏi danh sách đang hoạt động.

        Args:
            client_id: Mã định danh của client cần ngắt kết nối.

        Returns:
            None.
        """

    @abstractmethod
    async def emit(
        self,
        event_type: str,
        message: str,
        source: str = "system",
        data: Optional[Dict[str, Any]] = None,
        task_id: Optional[str] = None,
    ) -> None:
        """
        Phát một sự kiện có cấu trúc tới toàn bộ các WebSocket client đang kết nối.

        Args:
            event_type: Loại sự kiện (ví dụ: 'agent.thought', 'action.start', 'error').
            message: Nội dung thông báo hoặc log dễ đọc cho người dùng.
            source: Tên thành phần hoặc service phát ra sự kiện.
            data: Dữ liệu metadata có cấu trúc đính kèm (tùy chọn).
            task_id: Mã định danh tác vụ để gom nhóm sự kiện (tùy chọn).

        Returns:
            None.
        """
