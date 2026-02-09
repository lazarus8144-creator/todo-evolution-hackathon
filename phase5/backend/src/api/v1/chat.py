"""AI Chat endpoints."""
from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession

from ...database import get_session
from ...models.schemas import ChatMessage, ChatResponse
from ...services.auth_service import get_current_user_dependency
from ...services.ai_agent import AIAgent

router = APIRouter()


@router.post("", response_model=ChatResponse)
async def chat(
    message: ChatMessage,
    session: AsyncSession = Depends(get_session),
    current_user=Depends(get_current_user_dependency),
) -> ChatResponse:
    """Send a message to the AI chatbot."""
    agent = AIAgent(session, current_user.id)
    response = await agent.process_message(message.content)
    return ChatResponse(
        message=response.message,
        actions_taken=response.actions_taken,
    )


@router.websocket("/ws")
async def chat_websocket(
    websocket: WebSocket,
    session: AsyncSession = Depends(get_session),
) -> None:
    """WebSocket endpoint for real-time chat."""
    await websocket.accept()
    try:
        # Authenticate via first message
        auth_data = await websocket.receive_json()
        token = auth_data.get("token")
        if not token:
            await websocket.close(code=4001, reason="Authentication required")
            return

        # Validate token and get user
        from ...services.auth_service import AuthService
        auth_service = AuthService(session)
        try:
            user = await auth_service.get_current_user(token)
        except Exception:
            await websocket.close(code=4001, reason="Invalid token")
            return

        agent = AIAgent(session, user.id)

        while True:
            data = await websocket.receive_json()
            message = data.get("message", "")

            response = await agent.process_message(message)

            await websocket.send_json({
                "type": "response",
                "message": response.message,
                "actions_taken": response.actions_taken,
            })

    except WebSocketDisconnect:
        pass
