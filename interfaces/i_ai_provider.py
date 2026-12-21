from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from models.ai_response import AIResponse
from models.chat_message import ChatMessage
from models.connection_test_result import ConnectionTestResult


class IAIProvider(ABC):
    """Giao diện trừu tượng cho một AI provider sử dụng chuẩn API tương thích OpenAI."""

    @abstractmethod
    async def chat_completion(
        self,
        messages: List[ChatMessage],
        tools: Optional[List[Dict[str, Any]]] = None,
    ) -> AIResponse:
        """
        Gửi yêu cầu hoàn thành hội thoại (chat completion) kèm danh sách tool tùy chọn tới AI provider.

        Args:
            messages: Danh sách lịch sử tin nhắn theo thứ tự thời gian.
            tools: Danh sách định nghĩa tool theo chuẩn OpenAI (tùy chọn).

        Returns:
            Đối tượng AIResponse đã chuẩn hóa chứa nội dung văn bản và/hoặc các yêu cầu gọi tool.
        """

    @abstractmethod
    async def test_connection(self) -> ConnectionTestResult:
        """
        Kiểm tra kết nối mạng và thông tin xác thực tới AI provider đã cấu hình.

        Args:
            Không có.

        Returns:
            Đối tượng ConnectionTestResult mô tả trạng thái, độ trễ và thông báo lỗi nếu có.
        """
