from abc import ABC, abstractmethod
from typing import List, Optional

from interfaces.i_action import IAction
from models.agent_run_response import AgentRunResponse


class IAgentRunner(ABC):
    """Giao diện trừu tượng cho bộ điều phối quá trình suy luận AI và thực thi action theo prompt."""

    @abstractmethod
    async def run(
        self,
        prompt: str,
        actions: Optional[List[IAction]] = None,
        provider_name: Optional[str] = None,
        system_prompt: Optional[str] = None,
        prompt_name: Optional[str] = None,
        task_id: Optional[str] = None,
    ) -> AgentRunResponse:
        """
        Thực thi vòng lặp Agent với prompt đầu vào và danh sách các action khả dụng.

        Args:
            prompt: Yêu cầu hoặc mô tả tác vụ từ người dùng.
            actions: Danh sách action chỉ định riêng; dùng mặc định từ registry nếu bỏ trống.
            provider_name: Tên profile AI provider muốn sử dụng (tùy chọn).
            system_prompt: Chỉ dẫn hệ thống tùy chỉnh cho Agent (tùy chọn).
            prompt_name: Tên file prompt trong thư mục prompts nếu không truyền system_prompt (tùy chọn).
            task_id: Mã định danh tác vụ để theo dõi sự kiện Socket theo thời gian thực (tùy chọn).

        Returns:
            Đối tượng AgentRunResponse chứa kết quả cuối cùng và lịch sử thực thi.
        """
