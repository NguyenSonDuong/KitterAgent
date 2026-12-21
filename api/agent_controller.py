from typing import Any, Dict, List

from fastapi import APIRouter

from interfaces.i_action_registry import IActionRegistry
from interfaces.i_agent_runner import IAgentRunner
from interfaces.i_data_storage_service import IDataStorageService
from interfaces.i_prompt_service import IPromptService
from models.agent_run_record import AgentRunRecord
from models.agent_run_request import AgentRunRequest
from models.agent_run_response import AgentRunResponse


class AgentController:
    """REST controller quản lý action, prompt, lịch sử chạy và thực thi AI Agent."""

    def __init__(
        self,
        agent_runner: IAgentRunner,
        action_registry: IActionRegistry,
        prompt_service: IPromptService,
        storage_service: IDataStorageService,
    ) -> None:
        """
        Khởi tạo AgentController với các service được inject qua DI.

        Args:
            agent_runner: Bộ điều phối thực thi prompt và action.
            action_registry: Kho lưu trữ các action khả dụng.
            prompt_service: Service quản lý danh sách prompt hệ thống.
            storage_service: Service truy xuất lịch sử chạy Agent từ SQLite.

        Returns:
            None.
        """
        self._agent_runner = agent_runner
        self._action_registry = action_registry
        self._prompt_service = prompt_service
        self._storage_service = storage_service
        self.router = APIRouter(prefix="/agent", tags=["Agent"])
        self.router.add_api_route("/actions", self.list_actions, methods=["GET"])
        self.router.add_api_route("/prompts", self.list_prompts, methods=["GET"], response_model=List[str])
        self.router.add_api_route(
            "/history",
            self.list_history,
            methods=["GET"],
            response_model=List[AgentRunRecord],
        )
        self.router.add_api_route("/run", self.run_agent, methods=["POST"], response_model=AgentRunResponse)

    async def list_actions(self) -> List[Dict[str, Any]]:
        """
        Liệt kê toàn bộ các action đã đăng ký dưới dạng OpenAI tool schema.

        Args:
            Không có.

        Returns:
            Danh sách các dictionary tool schema chuẩn OpenAI.
        """
        return self._action_registry.to_openai_tools()

    async def list_prompts(self) -> List[str]:
        """
        Liệt kê tên các file prompt hệ thống hiện có trong thư mục prompts.

        Args:
            Không có.

        Returns:
            Danh sách tên prompt.
        """
        return self._prompt_service.list_prompts()

    async def list_history(self, limit: int = 20) -> List[AgentRunRecord]:
        """
        Lấy danh sách lịch sử các lượt chạy Agent gần nhất từ SQLite.

        Args:
            limit: Số lượng bản ghi tối đa cần trả về.

        Returns:
            Danh sách các đối tượng AgentRunRecord.
        """
        return self._storage_service.list_agent_runs(limit=limit)

    async def run_agent(self, request: AgentRunRequest) -> AgentRunResponse:
        """
        Thực thi AI Agent với prompt đầu vào và danh sách action tùy chọn.

        Args:
            request: Đối tượng AgentRunRequest chứa prompt, action_names, provider_name và prompt_name.

        Returns:
            Đối tượng AgentRunResponse chứa kết quả cuối cùng và lịch sử thực thi.
        """
        selected_actions = (
            self._action_registry.list_actions(request.action_names)
            if request.action_names is not None
            else None
        )
        return await self._agent_runner.run(
            prompt=request.prompt,
            actions=selected_actions,
            provider_name=request.provider_name,
            system_prompt=request.system_prompt,
            prompt_name=request.prompt_name,
            task_id=request.task_id,
        )
