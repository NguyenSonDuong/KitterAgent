import json
import time
from typing import Any, Dict, List, Optional

from openai import AsyncOpenAI

from core.provider_exception import ProviderException
from interfaces.i_ai_provider import IAIProvider
from models.ai_response import AIResponse
from models.chat_message import ChatMessage
from models.connection_test_result import ConnectionTestResult
from models.provider_config import ProviderConfig
from models.tool_call import ToolCall
from utils.provider_defaults import get_default_headers
from utils.time_helper import measure_latency_ms


class OpenAICompatibleProvider(IAIProvider):
    """Client thống nhất theo chuẩn OpenAI, hỗ trợ Local, OpenAI, Gemini và Anthropic."""

    def __init__(self, provider_name: str, config: ProviderConfig) -> None:
        """
        Khởi tạo AsyncOpenAI client dựa trên cấu hình của provider.

        Args:
            provider_name: Tên profile của provider.
            config: Đối tượng ProviderConfig chứa base_url, api_key, model và headers.

        Returns:
            None.
        """
        self._provider_name = provider_name
        self._config = config
        headers = {**get_default_headers(config.provider_type), **config.extra_headers}
        api_key = config.api_key or "not-required"
        self._client = AsyncOpenAI(
            api_key=api_key,
            base_url=config.base_url,
            timeout=config.timeout_seconds,
            default_headers=headers or None,
        )

    async def chat_completion(
        self,
        messages: List[ChatMessage],
        tools: Optional[List[Dict[str, Any]]] = None,
    ) -> AIResponse:
        """
        Thực hiện gọi API chat completion bất đồng bộ kèm danh sách tool schema tùy chọn.

        Args:
            messages: Lịch sử các tin nhắn hội thoại theo thứ tự.
            tools: Danh sách định nghĩa tool chuẩn OpenAI (tùy chọn).

        Returns:
            Đối tượng AIResponse chứa nội dung phản hồi và/hoặc danh sách tool calls.
        """
        serialized_messages = [self._serialize_message(msg) for msg in messages]
        request_kwargs: Dict[str, Any] = {
            "model": self._config.model,
            "messages": serialized_messages,
            "temperature": self._config.temperature,
        }
        if tools:
            request_kwargs["tools"] = tools

        try:
            completion = await self._client.chat.completions.create(**request_kwargs)
        except Exception as exc:
            raise ProviderException(
                f"AI request failed for provider '{self._provider_name}': {exc}"
            ) from exc

        choice = completion.choices[0]
        raw_message = choice.message
        parsed_tool_calls: List[ToolCall] = []

        if raw_message.tool_calls:
            for tc in raw_message.tool_calls:
                parsed_tool_calls.append(
                    ToolCall(
                        id=tc.id,
                        name=tc.function.name,
                        arguments=self._parse_tool_arguments(tc.function.arguments),
                    )
                )

        return AIResponse(
            content=raw_message.content,
            tool_calls=parsed_tool_calls,
            finish_reason=choice.finish_reason,
            model=completion.model,
        )

    async def test_connection(self) -> ConnectionTestResult:
        """
        Kiểm tra kết nối và xác thực bằng cách gửi một yêu cầu chat completion tối giản.

        Args:
            Không có.

        Returns:
            Đối tượng ConnectionTestResult chứa trạng thái, độ trễ đo được và chi tiết lỗi nếu có.
        """
        start_time = time.perf_counter()
        try:
            await self._client.chat.completions.create(
                model=self._config.model,
                messages=[{"role": "user", "content": "ping"}],
                max_tokens=5,
            )
            return ConnectionTestResult(
                provider_name=self._provider_name,
                provider_type=self._config.provider_type.value,
                model=self._config.model,
                success=True,
                latency_ms=measure_latency_ms(start_time),
                message="Connection successful.",
            )
        except Exception as exc:
            return ConnectionTestResult(
                provider_name=self._provider_name,
                provider_type=self._config.provider_type.value,
                model=self._config.model,
                success=False,
                latency_ms=measure_latency_ms(start_time),
                message="Connection failed.",
                error=str(exc),
            )

    def _serialize_message(self, message: ChatMessage) -> Dict[str, Any]:
        """
        Chuyển đổi đối tượng ChatMessage DTO sang dictionary chuẩn API của OpenAI.

        Args:
            message: Thực thể ChatMessage cần chuyển đổi.

        Returns:
            Dictionary định dạng tin nhắn phù hợp cho OpenAI chat completions.
        """
        payload: Dict[str, Any] = {"role": message.role}
        if message.content is not None:
            payload["content"] = message.content
        if message.tool_call_id is not None:
            payload["tool_call_id"] = message.tool_call_id
        if message.name is not None:
            payload["name"] = message.name
        if message.tool_calls:
            payload["tool_calls"] = [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.name,
                        "arguments": json.dumps(tc.arguments, ensure_ascii=False),
                    },
                }
                for tc in message.tool_calls
            ]
        return payload

    def _parse_tool_arguments(self, raw_arguments: str) -> Dict[str, Any]:
        """
        Phân tích an toàn chuỗi JSON tham số của tool call thành dictionary.

        Args:
            raw_arguments: Chuỗi JSON thô do mô hình AI trả về.

        Returns:
            Dictionary chứa tham số đã phân tích, hoặc dict rỗng nếu parse lỗi.
        """
        if not raw_arguments:
            return {}
        try:
            parsed = json.loads(raw_arguments)
            return parsed if isinstance(parsed, dict) else {"value": parsed}
        except json.JSONDecodeError:
            return {}
