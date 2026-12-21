import asyncio
from pathlib import Path
from typing import Any, Dict, List, Optional

import pytest
from fastapi.testclient import TestClient

from api.api_application import ApiApplication
from bootstrapper import Bootstrapper
from interfaces.i_agent_runner import IAgentRunner
from interfaces.i_ai_provider import IAIProvider
from interfaces.i_ai_provider_factory import IAIProviderFactory
from interfaces.i_config_service import IConfigService
from interfaces.i_data_storage_service import IDataStorageService
from interfaces.i_prompt_service import IPromptService
from interfaces.i_socket_notifier import ISocketNotifier
from models.ai_response import AIResponse
from models.chat_message import ChatMessage
from models.connection_test_result import ConnectionTestResult
from models.tool_call import ToolCall
from services.json_config_service import JsonConfigService


def _build_isolated_provider(tmp_path: Path):
    """
    Tạo ServiceProvider dùng thư mục tạm cho config, prompts và SQLite database.

    Args:
        tmp_path: Đường dẫn thư mục tạm của pytest.

    Returns:
        Thực thể ServiceProvider đã cấu hình cô lập.
    """
    config_file = tmp_path / "config.json"
    config_service = JsonConfigService(config_path=str(config_file))
    cfg = config_service.get_config()
    cfg.prompts_dir = str(tmp_path / "prompts")
    cfg.database_path = str(tmp_path / "data" / "test_agent.db")
    config_service.update_config(cfg)
    return Bootstrapper.build_provider(config_path=str(config_file))


def test_di_singleton_and_transient_lifetimes(tmp_path: Path) -> None:
    """
    Kiểm tra các service Singleton dùng chung một thực thể và cấu hình mặc định có đủ 4 provider.

    Args:
        tmp_path: Thư mục tạm của pytest.

    Returns:
        None.
    """
    provider = _build_isolated_provider(tmp_path)

    notifier_a = provider.get_service(ISocketNotifier)
    notifier_b = provider.get_service(ISocketNotifier)
    assert notifier_a is notifier_b

    config_service = provider.get_service(IConfigService)
    config = config_service.get_config()
    assert "local" in config.providers
    assert "openai" in config.providers
    assert "gemini" in config.providers
    assert "anthropic" in config.providers


def test_json_config_persistence_and_update(tmp_path: Path) -> None:
    """
    Kiểm tra JsonConfigService lưu và tải lại cấu hình JSON chính xác.

    Args:
        tmp_path: Thư mục tạm của pytest.

    Returns:
        None.
    """
    config_file = tmp_path / "config.json"
    service = JsonConfigService(config_path=str(config_file))
    current = service.get_config()
    current.active_provider = "gemini"
    service.update_config(current)

    reloaded = JsonConfigService(config_path=str(config_file)).get_config()
    assert reloaded.active_provider == "gemini"


def test_prompt_service_save_read_list_and_validation(tmp_path: Path) -> None:
    """
    Kiểm tra PromptService lưu, đọc, liệt kê file .txt và chặn tên prompt không hợp lệ.

    Args:
        tmp_path: Thư mục tạm của pytest.

    Returns:
        None.
    """
    provider = _build_isolated_provider(tmp_path)
    prompt_service = provider.get_service(IPromptService)

    prompt_service.save_prompt("default_system", "System prompt test content.")
    prompt_service.save_prompt("coder", "You are a Python architect.")

    assert prompt_service.get_prompt("default_system") == "System prompt test content."
    assert prompt_service.list_prompts() == ["coder", "default_system"]

    with pytest.raises(ValueError):
        prompt_service.get_prompt("../secret")


def test_sqlite_storage_kv_operations(tmp_path: Path) -> None:
    """
    Kiểm tra SqliteStorageService thực hiện CRUD dữ liệu JSON trên bảng kv_store.

    Args:
        tmp_path: Thư mục tạm của pytest.

    Returns:
        None.
    """
    provider = _build_isolated_provider(tmp_path)
    storage = provider.get_service(IDataStorageService)

    storage.save_item("notes", "note_1", {"title": "Hello", "count": 42})
    loaded = storage.get_item("notes", "note_1")
    assert loaded == {"title": "Hello", "count": 42}

    items = storage.list_items("notes")
    assert "note_1" in items

    assert storage.delete_item("notes", "note_1") is True
    assert storage.get_item("notes", "note_1") is None


def test_api_endpoints_and_websocket(tmp_path: Path) -> None:
    """
    Kiểm tra các REST endpoint của FastAPI và kết nối WebSocket qua TestClient.

    Args:
        tmp_path: Thư mục tạm của pytest.

    Returns:
        None.
    """
    provider = _build_isolated_provider(tmp_path)
    provider.get_service(IPromptService).save_prompt("default_system", "Test prompt.")
    app = provider.get_service(ApiApplication).app
    client = TestClient(app)

    config_resp = client.get("/config")
    assert config_resp.status_code == 200
    assert config_resp.json()["active_provider"] == "local"

    actions_resp = client.get("/agent/actions")
    assert actions_resp.status_code == 200
    action_names = [item["function"]["name"] for item in actions_resp.json()]
    assert "get_current_time" in action_names
    assert "calculate_expression" in action_names

    prompts_resp = client.get("/agent/prompts")
    assert prompts_resp.status_code == 200
    assert "default_system" in prompts_resp.json()

    history_resp = client.get("/agent/history")
    assert history_resp.status_code == 200
    assert history_resp.json() == []

    with client.websocket_connect("/ws/test-client") as websocket:
        welcome = websocket.receive_json()
        assert welcome["event_type"] == "socket.connected"
        assert welcome["data"]["client_id"] == "test-client"


def test_agent_runner_tool_call_socket_and_history(tmp_path: Path) -> None:
    """
    Kiểm tra AgentRunner gọi action, phát sự kiện Socket và tự động lưu lịch sử vào SQLite.

    Args:
        tmp_path: Thư mục tạm của pytest.

    Returns:
        None.
    """
    provider = _build_isolated_provider(tmp_path)
    provider.get_service(IPromptService).save_prompt("custom_math", "Solve math accurately.")
    notifier = provider.get_service(ISocketNotifier)
    emitted_events: List[str] = []

    async def capture_emit(
        event_type: str,
        message: str,
        source: str = "system",
        data: Optional[Dict[str, Any]] = None,
        task_id: Optional[str] = None,
    ) -> None:
        emitted_events.append(event_type)

    notifier.emit = capture_emit  # type: ignore[method-assign]

    class FakeProvider(IAIProvider):
        def __init__(self) -> None:
            self.turn = 0

        async def chat_completion(
            self,
            messages: List[ChatMessage],
            tools: Optional[List[Dict[str, Any]]] = None,
        ) -> AIResponse:
            self.turn += 1
            if self.turn == 1:
                assert messages[0].content == "Solve math accurately."
                return AIResponse(
                    content=None,
                    tool_calls=[
                        ToolCall(
                            id="call_1",
                            name="calculate_expression",
                            arguments={"expression": "(10 + 5) * 2"},
                        )
                    ],
                )
            return AIResponse(content="The result is 30.0.")

        async def test_connection(self) -> ConnectionTestResult:
            return ConnectionTestResult(
                provider_name="fake",
                provider_type="local",
                model="fake-model",
                success=True,
                latency_ms=1.0,
                message="OK",
            )

    factory = provider.get_service(IAIProviderFactory)
    factory.create_provider = lambda provider_name=None: FakeProvider()  # type: ignore[method-assign]

    runner = provider.get_service(IAgentRunner)
    result = asyncio.run(runner.run(prompt="What is (10 + 5) * 2?", prompt_name="custom_math"))

    assert result.success is True
    assert result.output == "The result is 30.0."
    assert result.iterations == 2
    assert len(result.executed_actions) == 1
    assert result.executed_actions[0]["result"] == "30.0"
    assert "agent.start" in emitted_events
    assert "action.start" in emitted_events
    assert "action.result" in emitted_events
    assert "agent.completed" in emitted_events

    storage = provider.get_service(IDataStorageService)
    history = storage.list_agent_runs(limit=5)
    assert len(history) == 1
    assert history[0].task_id == result.task_id
    assert history[0].output == "The result is 30.0."
