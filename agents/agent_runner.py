import uuid
from typing import Any, Dict, List, Optional

from interfaces.i_action import IAction
from interfaces.i_action_registry import IActionRegistry
from interfaces.i_agent_runner import IAgentRunner
from interfaces.i_ai_provider_factory import IAIProviderFactory
from interfaces.i_config_service import IConfigService
from interfaces.i_data_storage_service import IDataStorageService
from interfaces.i_prompt_service import IPromptService
from interfaces.i_socket_notifier import ISocketNotifier
from models.agent_run_record import AgentRunRecord
from models.agent_run_response import AgentRunResponse
from models.chat_message import ChatMessage


class AgentRunner(IAgentRunner):
    """Bộ điều phối vòng lặp suy luận AI và thực thi action, đồng thời phát log qua Socket và lưu lịch sử."""

    def __init__(
        self,
        config_service: IConfigService,
        provider_factory: IAIProviderFactory,
        action_registry: IActionRegistry,
        socket_notifier: ISocketNotifier,
        prompt_service: IPromptService,
        storage_service: IDataStorageService,
    ) -> None:
        """
        Khởi tạo AgentRunner với các service phụ thuộc được inject qua DI.

        Args:
            config_service: Service cung cấp giới hạn số vòng lặp và cấu hình provider mặc định.
            provider_factory: Factory dùng để khởi tạo IAIProvider mục tiêu.
            action_registry: Kho lưu trữ các action mặc định khi không truyền danh sách riêng.
            socket_notifier: Service phát sự kiện tiến trình theo thời gian thực qua WebSocket.
            prompt_service: Service đọc prompt hệ thống từ thư mục prompts.
            storage_service: Service lưu trữ lịch sử các lượt chạy Agent vào SQLite.

        Returns:
            None.
        """
        self._config_service = config_service
        self._provider_factory = provider_factory
        self._action_registry = action_registry
        self._socket_notifier = socket_notifier
        self._prompt_service = prompt_service
        self._storage_service = storage_service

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
        Thực thi vòng lặp gọi tool của Agent cho tới khi có câu trả lời cuối cùng hoặc đạt giới hạn vòng lặp.

        Args:
            prompt: Nội dung yêu cầu hoặc tác vụ từ người dùng.
            actions: Danh sách IAction chỉ định riêng cho lượt chạy này (tùy chọn).
            provider_name: Tên profile AI provider muốn sử dụng (tùy chọn).
            system_prompt: Câu lệnh hệ thống tùy chỉnh thay cho mặc định (tùy chọn).
            prompt_name: Tên file prompt trong thư mục prompts nếu không truyền system_prompt (tùy chọn).
            task_id: Mã định danh tác vụ để gom nhóm các sự kiện Socket (tùy chọn).

        Returns:
            Đối tượng AgentRunResponse chứa kết quả cuối cùng, số vòng lặp và lịch sử action đã chạy.
        """
        config = self._config_service.get_config()
        resolved_task_id = task_id or str(uuid.uuid4())
        resolved_provider = provider_name or config.active_provider
        resolved_system_prompt = self._resolve_system_prompt(system_prompt, prompt_name)
        active_actions = actions if actions is not None else self._action_registry.list_actions()
        action_map: Dict[str, IAction] = {action.name: action for action in active_actions}
        tools = [
            {
                "type": "function",
                "function": {
                    "name": action.name,
                    "description": action.description,
                    "parameters": action.parameters_schema,
                },
            }
            for action in active_actions
        ]

        messages: List[ChatMessage] = [
            ChatMessage(role="system", content=resolved_system_prompt),
            ChatMessage(role="user", content=prompt),
        ]

        executed_actions: List[Dict[str, Any]] = []
        max_iterations = config.max_agent_iterations

        await self._socket_notifier.emit(
            event_type="agent.start",
            message=f"Agent started using provider '{resolved_provider}'.",
            source="agent_runner",
            data={"prompt": prompt, "tools": list(action_map.keys())},
            task_id=resolved_task_id,
        )

        try:
            provider = self._provider_factory.create_provider(resolved_provider)
            for iteration in range(1, max_iterations + 1):
                await self._socket_notifier.emit(
                    event_type="agent.iteration",
                    message=f"Iteration {iteration}/{max_iterations}: requesting AI completion.",
                    source="agent_runner",
                    data={"iteration": iteration},
                    task_id=resolved_task_id,
                )

                response = await provider.chat_completion(
                    messages=messages,
                    tools=tools or None,
                )

                if not response.tool_calls:
                    final_output = response.content or ""
                    await self._socket_notifier.emit(
                        event_type="agent.completed",
                        message="Agent finished successfully.",
                        source="agent_runner",
                        data={"output": final_output, "iterations": iteration},
                        task_id=resolved_task_id,
                    )
                    run_response = AgentRunResponse(
                        task_id=resolved_task_id,
                        provider_name=resolved_provider,
                        success=True,
                        output=final_output,
                        iterations=iteration,
                        executed_actions=executed_actions,
                    )
                    self._persist_run(prompt, run_response)
                    return run_response

                messages.append(
                    ChatMessage(
                        role="assistant",
                        content=response.content,
                        tool_calls=response.tool_calls,
                    )
                )

                for tool_call in response.tool_calls:
                    observation = await self._execute_tool_call(
                        action_map=action_map,
                        tool_name=tool_call.name,
                        arguments=tool_call.arguments,
                        task_id=resolved_task_id,
                    )
                    executed_actions.append(
                        {
                            "name": tool_call.name,
                            "arguments": tool_call.arguments,
                            "result": observation,
                        }
                    )
                    messages.append(
                        ChatMessage(
                            role="tool",
                            tool_call_id=tool_call.id,
                            name=tool_call.name,
                            content=observation,
                        )
                    )

            limit_msg = f"Agent stopped after reaching max iterations ({max_iterations})."
            await self._socket_notifier.emit(
                event_type="agent.max_iterations",
                message=limit_msg,
                source="agent_runner",
                task_id=resolved_task_id,
            )
            limit_response = AgentRunResponse(
                task_id=resolved_task_id,
                provider_name=resolved_provider,
                success=False,
                output=limit_msg,
                iterations=max_iterations,
                executed_actions=executed_actions,
                error="Max iterations reached.",
            )
            self._persist_run(prompt, limit_response)
            return limit_response
        except Exception as exc:
            error_msg = str(exc)
            await self._socket_notifier.emit(
                event_type="agent.error",
                message=f"Agent execution failed: {error_msg}",
                source="agent_runner",
                data={"error": error_msg},
                task_id=resolved_task_id,
            )
            error_response = AgentRunResponse(
                task_id=resolved_task_id,
                provider_name=resolved_provider,
                success=False,
                output="",
                iterations=len(executed_actions),
                executed_actions=executed_actions,
                error=error_msg,
            )
            self._persist_run(prompt, error_response)
            return error_response

    def _resolve_system_prompt(
        self,
        system_prompt: Optional[str],
        prompt_name: Optional[str],
    ) -> str:
        """
        Xác định nội dung prompt hệ thống theo thứ tự ưu tiên: truyền trực tiếp, tên file, hoặc mặc định.

        Args:
            system_prompt: Chuỗi system prompt truyền trực tiếp (tùy chọn).
            prompt_name: Tên file prompt trong thư mục prompts (tùy chọn).

        Returns:
            Chuỗi nội dung system prompt hoàn chỉnh.
        """
        if system_prompt:
            return system_prompt
        if prompt_name:
            return self._prompt_service.get_prompt(prompt_name)
        try:
            return self._prompt_service.get_prompt("default_system")
        except FileNotFoundError:
            return "You are a helpful desktop AI agent. Use the provided tools when needed to answer accurately."

    def _persist_run(self, prompt: str, response: AgentRunResponse) -> None:
        """
        Lưu thông tin lượt chạy Agent vào cơ sở dữ liệu thông qua IDataStorageService.

        Args:
            prompt: Yêu cầu gốc từ người dùng.
            response: Đối tượng kết quả AgentRunResponse cần lưu.

        Returns:
            None.
        """
        self._storage_service.save_agent_run(
            AgentRunRecord(
                task_id=response.task_id,
                provider_name=response.provider_name,
                prompt=prompt,
                success=response.success,
                output=response.output,
                iterations=response.iterations,
                executed_actions=response.executed_actions,
                error=response.error,
            )
        )

    async def _execute_tool_call(
        self,
        action_map: Dict[str, IAction],
        tool_name: str,
        arguments: Dict[str, Any],
        task_id: str,
    ) -> str:
        """
        Thực thi một action đã đăng ký và phát sự kiện bắt đầu/kết thúc qua Socket.

        Args:
            action_map: Ánh xạ từ tên action sang thực thể IAction tương ứng.
            tool_name: Tên của action mà AI yêu cầu gọi.
            arguments: Dictionary chứa các tham số truyền vào cho action.
            task_id: Mã định danh tác vụ để gắn vào thông báo Socket.

        Returns:
            Chuỗi kết quả trả về từ action hoặc thông báo lỗi nếu thực thi thất bại.
        """
        action = action_map.get(tool_name)
        if action is None:
            return f"Error: Action '{tool_name}' is not registered."

        await self._socket_notifier.emit(
            event_type="action.start",
            message=f"Executing action '{tool_name}'.",
            source="agent_runner",
            data={"action": tool_name, "arguments": arguments},
            task_id=task_id,
        )

        try:
            result = await action.execute(arguments)
        except Exception as exc:
            result = f"Error executing '{tool_name}': {exc}"

        await self._socket_notifier.emit(
            event_type="action.result",
            message=f"Action '{tool_name}' completed.",
            source="agent_runner",
            data={"action": tool_name, "result": result},
            task_id=task_id,
        )
        return result
