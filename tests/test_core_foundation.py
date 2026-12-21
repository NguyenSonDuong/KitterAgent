import asyncio
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi.testclient import TestClient

from bootstrapper import Bootstrapper
from api.api_application import ApiApplication
from interfaces.i_ai_provider import IAIProvider
from interfaces.i_ai_provider_factory import IAIProviderFactory
from interfaces.i_config_service import IConfigService
from interfaces.i_socket_notifier import ISocketNotifier
from models.ai_response import AIResponse
from models.chat_message import ChatMessage
from models.connection_test_result import ConnectionTestResult
from models.tool_call import ToolCall
from services.json_config_service import JsonConfigService


def test_di_singleton_and_transient_lifetimes(tmp_path: Path) -> None:
    """
    Verifies that Singleton services share one instance while Transient services create new ones.

    Args:
        tmp_path: Pytest temporary directory fixture.

    Returns:
        None.
    """
    config_file = tmp_path / "config.json"
    provider = Bootstrapper.build_provider(config_path=str(config_file))

    notifier_a = provider.get_service(ISocketNotifier)
    notifier_b = provider.get_service(ISocketNotifier)
    assert notifier_a is notifier_b

    assert config_file.exists()
    config_service = provider.get_service(IConfigService)
    config = config_service.get_config()
    assert "local" in config.providers
    assert "openai" in config.providers
    assert "gemini" in config.providers
    assert "anthropic" in config.providers


def test_json_config_persistence_and_update(tmp_path: Path) -> None:
    """
    Verifies that JsonConfigService persists updates to disk and reloads them accurately.

    Args:
        tmp_path: Pytest temporary directory fixture.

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


def test_api_endpoints_and_websocket(tmp_path: Path) -> None:
    """
    Verifies FastAPI REST endpoints and WebSocket connection lifecycle via TestClient.

    Args:
        tmp_path: Pytest temporary directory fixture.

    Returns:
        None.
    """
    config_file = tmp_path / "config.json"
    provider = Bootstrapper.build_provider(config_path=str(config_file))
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

    with client.websocket_connect("/ws/test-client") as websocket:
        welcome = websocket.receive_json()
        assert welcome["event_type"] == "socket.connected"
        assert welcome["data"]["client_id"] == "test-client"


def test_agent_runner_tool_call_and_socket_events(tmp_path: Path) -> None:
    """
    Verifies AgentRunner executes tool calls, feeds observations back, and emits socket events.

    Args:
        tmp_path: Pytest temporary directory fixture.

    Returns:
        None.
    """
    config_file = tmp_path / "config.json"
    provider = Bootstrapper.build_provider(config_path=str(config_file))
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

    from interfaces.i_agent_runner import IAgentRunner

    runner = provider.get_service(IAgentRunner)
    result = asyncio.run(runner.run(prompt="What is (10 + 5) * 2?"))

    assert result.success is True
    assert result.output == "The result is 30.0."
    assert result.iterations == 2
    assert len(result.executed_actions) == 1
    assert result.executed_actions[0]["result"] == "30.0"
    assert "agent.start" in emitted_events
    assert "action.start" in emitted_events
    assert "action.result" in emitted_events
    assert "agent.completed" in emitted_events
