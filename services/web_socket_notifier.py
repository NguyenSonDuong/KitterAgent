import uuid
from typing import Any, Dict, List, Optional

from fastapi import WebSocket

from interfaces.i_socket_notifier import ISocketNotifier
from models.socket_event import SocketEvent


class WebSocketNotifier(ISocketNotifier):
    """Service Singleton quản lý các kết nối WebSocket và phát sự kiện real-time tới client."""

    def __init__(self) -> None:
        """
        Khởi tạo danh sách quản lý các kết nối WebSocket đang hoạt động.

        Args:
            Không có.

        Returns:
            None.
        """
        self._connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, client_id: Optional[str] = None) -> str:
        """
        Chấp nhận kết nối WebSocket từ client và lưu vào danh sách đang hoạt động.

        Args:
            websocket: Kết nối WebSocket gửi tới từ FastAPI.
            client_id: Mã định danh client tùy chọn; tự sinh UUID nếu bỏ trống.

        Returns:
            Chuỗi mã định danh đã gán cho client.
        """
        await websocket.accept()
        assigned_id = client_id or str(uuid.uuid4())
        self._connections[assigned_id] = websocket
        await self.emit(
            event_type="socket.connected",
            message=f"Client '{assigned_id}' connected.",
            source="socket",
            data={"client_id": assigned_id},
        )
        return assigned_id

    def disconnect(self, client_id: str) -> None:
        """
        Gỡ bỏ một client đã ngắt kết nối khỏi danh sách quản lý.

        Args:
            client_id: Mã định danh của client cần xóa.

        Returns:
            None.
        """
        self._connections.pop(client_id, None)

    async def emit(
        self,
        event_type: str,
        message: str,
        source: str = "system",
        data: Optional[Dict[str, Any]] = None,
        task_id: Optional[str] = None,
    ) -> None:
        """
        Đóng gói sự kiện SocketEvent dạng JSON và phát tới toàn bộ client đang kết nối.

        Args:
            event_type: Mã loại sự kiện.
            message: Nội dung mô tả sự kiện dễ đọc.
            source: Tên thành phần hoặc service phát sự kiện.
            data: Dữ liệu chi tiết đính kèm (tùy chọn).
            task_id: Mã định danh tác vụ liên kết (tùy chọn).

        Returns:
            None.
        """
        if not self._connections:
            return

        event = SocketEvent(
            event_type=event_type,
            message=message,
            source=source,
            data=data or {},
            task_id=task_id,
        )
        payload = event.model_dump(mode="json")
        stale_clients: List[str] = []

        for client_id, websocket in list(self._connections.items()):
            try:
                await websocket.send_json(payload)
            except Exception:
                stale_clients.append(client_id)

        for stale_id in stale_clients:
            self.disconnect(stale_id)
