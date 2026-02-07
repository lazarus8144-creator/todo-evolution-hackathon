"""
Phase 3: AI Agent service using Groq.

Orchestrates conversations between users and the AI assistant.
Handles message processing, tool execution, and context management.
"""

import json
import logging
from datetime import datetime
from typing import Optional

from groq import Groq
from sqlmodel import Session, select

from ..config import settings
from ..models.database import Conversation, AIMessage
from .chat_tools import CHAT_TOOLS, ChatToolExecutor

logger = logging.getLogger(__name__)

# System prompt for the AI assistant
SYSTEM_PROMPT = """You are a helpful AI assistant that manages todo tasks for the user. You can:

1. Create new tasks when the user wants to add something to their list
2. List their existing tasks
3. Mark tasks as completed
4. Update task details
5. Delete tasks

When the user asks you to do something with their tasks, use the appropriate tool.
Be concise and helpful. Confirm actions after completing them.

If the user's request is ambiguous about which task to modify, ask for clarification by listing their tasks first.
Always be friendly and efficient."""


class AIAgentService:
    """
    AI Agent service that processes user messages and generates responses.

    Uses Groq for LLM inference with function calling to execute task operations.
    """

    def __init__(self):
        """Initialize the AI agent with Groq client."""
        if settings.groq_api_key:
            self.client = Groq(api_key=settings.groq_api_key)
        else:
            self.client = None
            logger.warning("GROQ_API_KEY not configured - AI features disabled")

        self.model = settings.groq_model
        self.max_tokens = settings.groq_max_tokens
        self.temperature = settings.groq_temperature

    def create_conversation(self, db: Session, user_id: str) -> Conversation:
        """
        Create a new conversation for the user.

        Args:
            db: Database session
            user_id: User ID from JWT

        Returns:
            Conversation: The newly created conversation
        """
        conversation = Conversation(
            user_id=user_id,
            started_at=datetime.utcnow(),
            is_active=True,
        )
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        return conversation

    def get_conversation(
        self, db: Session, user_id: str, conversation_id: str
    ) -> Optional[Conversation]:
        """
        Get a conversation by ID, ensuring it belongs to the user.

        Args:
            db: Database session
            user_id: User ID from JWT
            conversation_id: Conversation ID to retrieve

        Returns:
            Conversation or None if not found/not owned
        """
        statement = select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id,
        )
        return db.exec(statement).first()

    def get_conversations(
        self, db: Session, user_id: str, active_only: bool = True
    ) -> list[Conversation]:
        """
        Get all conversations for a user.

        Args:
            db: Database session
            user_id: User ID from JWT
            active_only: If True, only return active conversations

        Returns:
            list[Conversation]: User's conversations ordered by last activity
        """
        statement = select(Conversation).where(Conversation.user_id == user_id)
        if active_only:
            statement = statement.where(Conversation.is_active == True)
        statement = statement.order_by(Conversation.started_at.desc())
        return list(db.exec(statement).all())

    def get_messages(
        self, db: Session, conversation_id: str, limit: int = 50
    ) -> list[AIMessage]:
        """
        Get messages for a conversation.

        Args:
            db: Database session
            conversation_id: Conversation ID
            limit: Maximum number of messages to return

        Returns:
            list[AIMessage]: Messages in chronological order
        """
        statement = (
            select(AIMessage)
            .where(AIMessage.conversation_id == conversation_id)
            .order_by(AIMessage.created_at)
            .limit(limit)
        )
        return list(db.exec(statement).all())

    def process_message(
        self,
        db: Session,
        user_id: str,
        conversation_id: str,
        user_message: str,
    ) -> tuple[AIMessage, AIMessage]:
        """
        Process a user message and generate an AI response.

        Args:
            db: Database session
            user_id: User ID from JWT
            conversation_id: Conversation ID
            user_message: The user's message content

        Returns:
            tuple[AIMessage, AIMessage]: (user_message, assistant_message)
        """
        # Save user message
        user_msg = AIMessage(
            conversation_id=conversation_id,
            role="user",
            content=user_message,
            created_at=datetime.utcnow(),
        )
        db.add(user_msg)
        db.commit()
        db.refresh(user_msg)

        # Get conversation history for context
        history = self.get_messages(db, conversation_id, limit=20)

        # Build messages for Groq
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        for msg in history:
            messages.append({"role": msg.role, "content": msg.content})

        # Generate AI response
        assistant_content, tool_calls, tool_results, tokens = self._generate_response(
            db=db,
            user_id=user_id,
            messages=messages,
        )

        # Save assistant message
        assistant_msg = AIMessage(
            conversation_id=conversation_id,
            role="assistant",
            content=assistant_content,
            tool_calls=tool_calls,
            tool_results=tool_results,
            tokens_used=tokens,
            created_at=datetime.utcnow(),
        )
        db.add(assistant_msg)

        # Update conversation last_message_at
        conversation = db.get(Conversation, conversation_id)
        if conversation:
            conversation.last_message_at = datetime.utcnow()

        db.commit()
        db.refresh(assistant_msg)

        return user_msg, assistant_msg

    def _generate_response(
        self,
        db: Session,
        user_id: str,
        messages: list[dict],
    ) -> tuple[str, Optional[dict], Optional[dict], Optional[int]]:
        """
        Generate an AI response using Groq.

        Args:
            db: Database session
            user_id: User ID for tool execution
            messages: Conversation history

        Returns:
            tuple: (content, tool_calls, tool_results, tokens_used)
        """
        if not self.client:
            return (
                "I'm sorry, but AI features are currently unavailable. "
                "Please configure the GROQ_API_KEY environment variable.",
                None,
                None,
                None,
            )

        try:
            # First API call - may include tool calls
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=CHAT_TOOLS,
                tool_choice="auto",
                max_tokens=self.max_tokens,
                temperature=self.temperature,
            )

            assistant_message = response.choices[0].message
            tokens_used = response.usage.total_tokens if response.usage else None

            # Check if we need to execute tools
            if assistant_message.tool_calls:
                tool_executor = ChatToolExecutor(db, user_id)
                tool_calls_data = []
                tool_results_data = []

                for tool_call in assistant_message.tool_calls:
                    tool_name = tool_call.function.name
                    try:
                        arguments = json.loads(tool_call.function.arguments)
                    except json.JSONDecodeError:
                        arguments = {}

                    # Execute the tool
                    result = tool_executor.execute(tool_name, arguments)

                    tool_calls_data.append({
                        "id": tool_call.id,
                        "name": tool_name,
                        "arguments": arguments,
                    })
                    tool_results_data.append({
                        "tool_call_id": tool_call.id,
                        "result": result,
                    })

                    # Add tool result to messages for follow-up
                    messages.append({
                        "role": "assistant",
                        "content": assistant_message.content or "",
                        "tool_calls": [
                            {
                                "id": tool_call.id,
                                "type": "function",
                                "function": {
                                    "name": tool_name,
                                    "arguments": tool_call.function.arguments,
                                },
                            }
                        ],
                    })
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(result),
                    })

                # Get final response after tool execution
                final_response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=self.max_tokens,
                    temperature=self.temperature,
                )

                final_content = final_response.choices[0].message.content or ""
                if final_response.usage:
                    tokens_used = (tokens_used or 0) + final_response.usage.total_tokens

                return (
                    final_content,
                    {"calls": tool_calls_data},
                    {"results": tool_results_data},
                    tokens_used,
                )

            # No tool calls - return direct response
            return (
                assistant_message.content or "",
                None,
                None,
                tokens_used,
            )

        except Exception as e:
            logger.error(f"Groq API error: {e}")
            return (
                f"I encountered an error processing your request: {str(e)}",
                None,
                None,
                None,
            )

    def archive_conversation(
        self, db: Session, user_id: str, conversation_id: str
    ) -> bool:
        """
        Archive (soft delete) a conversation.

        Args:
            db: Database session
            user_id: User ID from JWT
            conversation_id: Conversation ID to archive

        Returns:
            bool: True if archived, False if not found
        """
        conversation = self.get_conversation(db, user_id, conversation_id)
        if not conversation:
            return False

        conversation.is_active = False
        db.commit()
        return True
