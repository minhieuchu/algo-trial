from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from websocket import websocket_connection_manager


class WebsocketRouter:
    def __init__(self):
        self.route = APIRouter(prefix="/ws")
        self.route.add_api_websocket_route(path="/report", endpoint=self.connect)

    @staticmethod
    async def connect(websocket: WebSocket, user_id: str):
        await websocket_connection_manager.connect(websocket, user_id)
        try:
            while True:
                await websocket.receive_text()
        except WebSocketDisconnect:
            websocket_connection_manager.disconnect(user_id)
