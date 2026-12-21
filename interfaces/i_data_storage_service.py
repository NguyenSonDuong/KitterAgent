from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from models.agent_run_record import AgentRunRecord


class IDataStorageService(ABC):
    """Giao diện trừu tượng cho service lưu trữ dữ liệu bền vững (Key-Value JSON và lịch sử Agent)."""

    @abstractmethod
    def save_item(self, collection: str, key: str, data: Dict[str, Any]) -> None:
        """
        Lưu hoặc cập nhật một bản ghi JSON theo tên bảng/nhóm và khóa định danh.

        Args:
            collection: Tên nhóm dữ liệu (namespace/collection).
            key: Khóa định danh duy nhất của bản ghi trong collection.
            data: Dữ liệu dictionary cần lưu trữ dưới dạng JSON.

        Returns:
            None.
        """

    @abstractmethod
    def get_item(self, collection: str, key: str) -> Optional[Dict[str, Any]]:
        """
        Truy xuất một bản ghi JSON theo collection và khóa định danh.

        Args:
            collection: Tên nhóm dữ liệu.
            key: Khóa định danh cần tìm.

        Returns:
            Dictionary dữ liệu đã lưu hoặc None nếu không tồn tại.
        """

    @abstractmethod
    def list_items(self, collection: str) -> Dict[str, Dict[str, Any]]:
        """
        Liệt kê toàn bộ các bản ghi nằm trong một collection.

        Args:
            collection: Tên nhóm dữ liệu cần lấy danh sách.

        Returns:
            Dictionary ánh xạ từ item key sang nội dung JSON tương ứng.
        """

    @abstractmethod
    def delete_item(self, collection: str, key: str) -> bool:
        """
        Xóa một bản ghi khỏi collection theo khóa định danh.

        Args:
            collection: Tên nhóm dữ liệu.
            key: Khóa định danh của bản ghi cần xóa.

        Returns:
            True nếu có bản ghi bị xóa, False nếu không tìm thấy.
        """

    @abstractmethod
    def save_agent_run(self, record: AgentRunRecord) -> None:
        """
        Lưu lại lịch sử một lượt chạy Agent vào cơ sở dữ liệu.

        Args:
            record: Đối tượng AgentRunRecord chứa thông tin lượt chạy.

        Returns:
            None.
        """

    @abstractmethod
    def list_agent_runs(self, limit: int = 20) -> List[AgentRunRecord]:
        """
        Lấy danh sách các lượt chạy Agent gần nhất.

        Args:
            limit: Số lượng bản ghi tối đa cần trả về.

        Returns:
            Danh sách các đối tượng AgentRunRecord sắp xếp mới nhất trước.
        """
