"""AI Agent service for natural language task management."""
from dataclasses import dataclass
from typing import Any
from uuid import UUID

import anthropic
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import get_settings
from ..models.schemas import TaskCreate, TaskUpdate, PriorityLevel
from .task_service import TaskService
from .category_service import CategoryService
from .tag_service import TagService

settings = get_settings()


@dataclass
class AgentResponse:
    """Response from the AI agent."""

    message: str
    actions_taken: list[str]


class AIAgent:
    """AI agent for natural language task management."""

    def __init__(self, session: AsyncSession, user_id: UUID):
        self.session = session
        self.user_id = user_id
        self.task_service = TaskService(session)
        self.category_service = CategoryService(session)
        self.tag_service = TagService(session)
        self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.actions_taken: list[str] = []

    def _get_tools(self) -> list[dict]:
        """Get tool definitions for the AI agent."""
        return [
            {
                "name": "create_task",
                "description": "Create a new task for the user",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "title": {
                            "type": "string",
                            "description": "The task title",
                        },
                        "description": {
                            "type": "string",
                            "description": "Optional task description",
                        },
                        "priority": {
                            "type": "string",
                            "enum": ["low", "medium", "high", "urgent"],
                            "description": "Task priority level",
                        },
                        "due_date": {
                            "type": "string",
                            "description": "Due date in ISO format (YYYY-MM-DDTHH:MM:SS)",
                        },
                    },
                    "required": ["title"],
                },
            },
            {
                "name": "list_tasks",
                "description": "List the user's tasks with optional filtering",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "completed": {
                            "type": "boolean",
                            "description": "Filter by completion status",
                        },
                        "priority": {
                            "type": "string",
                            "enum": ["low", "medium", "high", "urgent"],
                            "description": "Filter by priority",
                        },
                    },
                },
            },
            {
                "name": "complete_task",
                "description": "Mark a task as completed",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "task_id": {
                            "type": "string",
                            "description": "The UUID of the task to complete",
                        },
                    },
                    "required": ["task_id"],
                },
            },
            {
                "name": "delete_task",
                "description": "Delete a task",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "task_id": {
                            "type": "string",
                            "description": "The UUID of the task to delete",
                        },
                    },
                    "required": ["task_id"],
                },
            },
        ]

    async def _execute_tool(self, tool_name: str, tool_input: dict) -> str:
        """Execute a tool and return the result."""
        if tool_name == "create_task":
            task_data = TaskCreate(
                title=tool_input["title"],
                description=tool_input.get("description"),
                priority=PriorityLevel(tool_input.get("priority", "medium")),
                due_date=tool_input.get("due_date"),
            )
            task = await self.task_service.create(task_data, self.user_id)
            self.actions_taken.append(f"Created task: {task.title}")
            return f"Task created successfully with ID: {task.id}"

        elif tool_name == "list_tasks":
            from ..models.schemas import TaskFilter

            filters = TaskFilter(
                completed=tool_input.get("completed"),
                priority=[tool_input["priority"]] if tool_input.get("priority") else None,
            )
            result = await self.task_service.list(filters, self.user_id)
            tasks_summary = "\n".join(
                [
                    f"- [{t.id}] {t.title} (Priority: {t.priority}, Completed: {t.completed})"
                    for t in result.items
                ]
            )
            self.actions_taken.append(f"Listed {len(result.items)} tasks")
            return f"Found {result.total} tasks:\n{tasks_summary}" if result.items else "No tasks found."

        elif tool_name == "complete_task":
            task = await self.task_service.complete(
                UUID(tool_input["task_id"]), self.user_id
            )
            if task:
                self.actions_taken.append(f"Completed task: {task.title}")
                return f"Task '{task.title}' marked as completed."
            return "Task not found."

        elif tool_name == "delete_task":
            deleted = await self.task_service.delete(
                UUID(tool_input["task_id"]), self.user_id
            )
            if deleted:
                self.actions_taken.append("Deleted task")
                return "Task deleted successfully."
            return "Task not found."

        return "Unknown tool."

    async def process_message(self, message: str) -> AgentResponse:
        """Process a natural language message and execute actions."""
        self.actions_taken = []

        system_prompt = """You are a helpful task management assistant. You help users manage their todos by:
- Creating new tasks with titles, descriptions, priorities, and due dates
- Listing their existing tasks with optional filters
- Completing tasks when requested
- Deleting tasks when requested

Be concise and helpful. When users ask to create tasks, extract the relevant information and use the tools.
When listing tasks, provide a clear summary.
Always confirm what actions you've taken."""

        messages = [{"role": "user", "content": message}]

        # Initial API call
        response = self.client.messages.create(
            model=settings.ai_model,
            max_tokens=settings.ai_max_tokens,
            system=system_prompt,
            tools=self._get_tools(),
            messages=messages,
        )

        # Process tool calls in a loop
        while response.stop_reason == "tool_use":
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    result = await self._execute_tool(block.name, block.input)
                    tool_results.append(
                        {
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": result,
                        }
                    )

            # Continue conversation with tool results
            messages.append({"role": "assistant", "content": response.content})
            messages.append({"role": "user", "content": tool_results})

            response = self.client.messages.create(
                model=settings.ai_model,
                max_tokens=settings.ai_max_tokens,
                system=system_prompt,
                tools=self._get_tools(),
                messages=messages,
            )

        # Extract final text response
        final_message = ""
        for block in response.content:
            if hasattr(block, "text"):
                final_message = block.text
                break

        return AgentResponse(message=final_message, actions_taken=self.actions_taken)
