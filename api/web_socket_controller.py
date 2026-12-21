from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from interfaces.i_socket_notifier import ISocketNotifier


class WebSocketController:
    """WebSocket controller handling real-time client subscriptions for process logs."""

    def __init__(self, socket_notifier: ISocketNotifier) -> None:
        """
        Initializes the WebSocketController with an injected ISocketNotifier.

        Args:
            socket_notifier: Singleton socket service managing connected clients.

        Returns:
            None.
        """
        self._socket_notifier = socket_notifier
        self.router = APIRouter(tags=["WebSocket"])
        self.router.add_api_websocket_route("/ws", self.websocket_endpoint)
        self.router.add_api_websocket_route("/ws/{client_id}", self.websocket_with_id_endpoint)

    async def websocket_endpoint(self, websocket: WebSocket) -> None:
        """
        Accepts a WebSocket connection with an auto-generated client ID.

        Args:
            websocket: The incoming FastAPI WebSocket connection.

        Returns:
            None.
        """
        await self._handle_connection(websocket, None)

    async def websocket_with_id_endpoint(self, websocket: WebSocket, client_id: str) -> None:
        """
        Accepts a WebSocket connection with an explicit client ID.

        Args:
            websocket: The incoming FastAPI WebSocket connection.
            client_id: Client-provided identifier.

        Returns:
            None.
        """
        await self._handle_connection(websocket, client_id)

    async def _handle_connection(self, websocket: WebSocket, client_id: str | None) -> None:
        """
        Keeps the WebSocket connection open until the client disconnects.

        Args:
            websocket: The active FastAPI WebSocket connection.
            client_id: Optional client identifier.

        Returns:
            None.
        """
        assigned_id = await self._socket_notifier.connect(websocket, client_id)
        try:
            while True:
                await websocket.receive_text()
        except WebSocketDisconnect:
            self._socket_notifier.disconnect(assigned_id)
