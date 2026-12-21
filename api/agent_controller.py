from typing import Any, Dict, List

from fastapi import APIRouter

from interfaces.i_action_registry import IActionRegistry
from interfaces.i_agent_runner import IAgentRunner
from models.agent_run_request import AgentRunRequest
from models.agent_run_response import AgentRunResponse


class AgentController:
    """REST controller for listing available actions and running the AI agent."""

    def __init__(
        self,
        agent_runner: IAgentRunner,
        action_registry: IActionRegistry,
    ) -> None:
        """
        Initializes the AgentController with injected runner and action registry.

        Args:
            agent_runner: Orchestrator executing prompts and actions.
            action_registry: Registry of available agent actions.

        Returns:
            None.
        """
        self._agent_runner = agent_runner
        self._action_registry = action_registry
        self.router = APIRouter(prefix="/agent", tags=["Agent"])
        self.router.add_api_route("/actions", self.list_actions, methods=["GET"])
        self.router.add_api_route("/run", self.run_agent, methods=["POST"], response_model=AgentRunResponse)

    async def list_actions(self) -> List[Dict[str, Any]]:
        """
        Lists all actions currently registered in the agent action registry.

        Args:
            None.

        Returns:
            A list of OpenAI-compatible tool schema dictionaries.
        """
        return self._action_registry.to_openai_tools()

    async def run_agent(self, request: AgentRunRequest) -> AgentRunResponse:
        """
        Executes the AI agent with the given prompt and optional action subset.

        Args:
            request: AgentRunRequest containing prompt, action_names, and provider_name.

        Returns:
            AgentRunResponse with final output and execution trace.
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
            task_id=request.task_id,
        )
