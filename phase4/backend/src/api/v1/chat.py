"""
Phase 3: Chat API endpoints for AI chatbot.

Provides endpoints for managing conversations and sending messages.
All endpoints require JWT authentication.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from ..dependencies import get_db, get_current_user
from ...models.schemas import (
    ConversationCreateRequest,
    ChatMessageRequest,
    ConversationResponse,
    ConversationDetailResponse,
    ConversationListResponse,
    ChatMessageResponse,
    ChatResponse,
)
from ...services.ai_agent import AIAgentService

router = APIRouter(prefix="/chat", tags=["chat"])

# Singleton AI agent service
ai_agent = AIAgentService()


@router.post(
    "/conversations",
    response_model=ConversationDetailResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new conversation",
    description="Start a new chat conversation. Optionally include an initial message.",
)
async def create_conversation(
    request: ConversationCreateRequest = None,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """
    Create a new conversation for the authenticated user.

    If an initial message is provided, it will be processed immediately.
    """
    # Create the conversation
    conversation = ai_agent.create_conversation(db, user_id)

    # If initial message provided, process it
    messages = []
    if request and request.initial_message:
        user_msg, assistant_msg = ai_agent.process_message(
            db=db,
            user_id=user_id,
            conversation_id=conversation.id,
            user_message=request.initial_message,
        )
        messages = [
            ChatMessageResponse.model_validate(user_msg),
            ChatMessageResponse.model_validate(assistant_msg),
        ]

    return ConversationDetailResponse(
        id=conversation.id,
        started_at=conversation.started_at,
        last_message_at=conversation.last_message_at,
        is_active=conversation.is_active,
        messages=messages,
    )


@router.get(
    "/conversations",
    response_model=ConversationListResponse,
    summary="List conversations",
    description="Get all conversations for the authenticated user.",
)
async def list_conversations(
    active_only: bool = True,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """
    List all conversations for the authenticated user.

    By default, only active (non-archived) conversations are returned.
    """
    conversations = ai_agent.get_conversations(db, user_id, active_only)
    return ConversationListResponse(
        conversations=[
            ConversationResponse.model_validate(c) for c in conversations
        ]
    )


@router.get(
    "/conversations/{conversation_id}",
    response_model=ConversationDetailResponse,
    summary="Get conversation with messages",
    description="Get a specific conversation including its message history.",
)
async def get_conversation(
    conversation_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """
    Get a conversation with its message history.

    Returns the last 50 messages by default.
    """
    conversation = ai_agent.get_conversation(db, user_id, conversation_id)
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )

    messages = ai_agent.get_messages(db, conversation_id)
    return ConversationDetailResponse(
        id=conversation.id,
        started_at=conversation.started_at,
        last_message_at=conversation.last_message_at,
        is_active=conversation.is_active,
        messages=[ChatMessageResponse.model_validate(m) for m in messages],
    )


@router.post(
    "/conversations/{conversation_id}/messages",
    response_model=ChatResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Send a message",
    description="Send a message to a conversation and get an AI response.",
)
async def send_message(
    conversation_id: str,
    request: ChatMessageRequest,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """
    Send a message to a conversation.

    The AI will process the message and respond, potentially executing
    tool calls to manage tasks.
    """
    # Verify conversation exists and belongs to user
    conversation = ai_agent.get_conversation(db, user_id, conversation_id)
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )

    if not conversation.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Conversation is archived",
        )

    # Process the message
    user_msg, assistant_msg = ai_agent.process_message(
        db=db,
        user_id=user_id,
        conversation_id=conversation_id,
        user_message=request.content,
    )

    return ChatResponse(
        user_message=ChatMessageResponse.model_validate(user_msg),
        assistant_message=ChatMessageResponse.model_validate(assistant_msg),
    )


@router.delete(
    "/conversations/{conversation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Archive a conversation",
    description="Archive (soft delete) a conversation.",
)
async def archive_conversation(
    conversation_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """
    Archive a conversation.

    Archived conversations are not deleted but hidden from the list.
    """
    success = ai_agent.archive_conversation(db, user_id, conversation_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )
    return None
