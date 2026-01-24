"""
Phase 3: MCP Tool definitions for AI chatbot.

Provides 5 tools that map natural language intents to TaskService operations:
- todo_create: Create a new task
- todo_list: List user's tasks
- todo_mark_complete: Mark a task as completed
- todo_update: Update task details
- todo_delete: Delete a task

These tools are designed for use with Groq's function calling feature.
"""

from typing import Optional
from datetime import datetime
from sqlmodel import Session

from .task_service import TaskService


# Tool definitions for Groq function calling
CHAT_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "todo_create",
            "description": "Create a new todo task for the user. Use this when the user wants to add a task, reminder, or item to their list.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "The title or name of the task (1-500 characters)",
                    },
                    "description": {
                        "type": "string",
                        "description": "Optional detailed description of the task (max 2000 characters)",
                    },
                },
                "required": ["title"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "todo_list",
            "description": "List the user's todo tasks. Use this when the user wants to see their tasks, check what's pending, or review their list.",
            "parameters": {
                "type": "object",
                "properties": {
                    "completed": {
                        "type": "boolean",
                        "description": "Filter by completion status. True for completed tasks, False for pending, null for all tasks.",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of tasks to return (default: 20, max: 100)",
                    },
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "todo_mark_complete",
            "description": "Mark a task as completed. Use this when the user says they finished, completed, or done with a task.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": ["integer", "string"],
                        "description": "The ID of the task to mark as complete (number)",
                    },
                },
                "required": ["task_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "todo_update",
            "description": "Update an existing task's title or description. Use this when the user wants to change or modify a task.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": ["integer", "string"],
                        "description": "The ID of the task to update (number)",
                    },
                    "title": {
                        "type": "string",
                        "description": "New title for the task",
                    },
                    "description": {
                        "type": "string",
                        "description": "New description for the task",
                    },
                },
                "required": ["task_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "todo_delete",
            "description": "Delete a task from the user's list. Use this when the user wants to remove or delete a task.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": ["integer", "string"],
                        "description": "The ID of the task to delete (number)",
                    },
                },
                "required": ["task_id"],
            },
        },
    },
]


class ChatToolExecutor:
    """
    Executes chat tools by delegating to TaskService.

    All tool executions are scoped to the user_id from the JWT token,
    ensuring multi-tenant isolation.
    """

    def __init__(self, db: Session, user_id: str):
        """
        Initialize the tool executor.

        Args:
            db: Database session for task operations
            user_id: User ID from JWT (for multi-tenant isolation)
        """
        self.db = db
        self.user_id = user_id
        self.task_service = TaskService()

    def execute(self, tool_name: str, arguments: dict) -> dict:
        """
        Execute a tool by name with the given arguments.

        Args:
            tool_name: Name of the tool to execute
            arguments: Tool arguments from AI

        Returns:
            dict: Tool execution result with success status and data/error
        """
        start_time = datetime.utcnow()

        try:
            if tool_name == "todo_create":
                result = self._create_task(arguments)
            elif tool_name == "todo_list":
                result = self._list_tasks(arguments)
            elif tool_name == "todo_mark_complete":
                result = self._mark_complete(arguments)
            elif tool_name == "todo_update":
                result = self._update_task(arguments)
            elif tool_name == "todo_delete":
                result = self._delete_task(arguments)
            else:
                result = {"success": False, "error": f"Unknown tool: {tool_name}"}

            duration_ms = int((datetime.utcnow() - start_time).total_seconds() * 1000)
            result["duration_ms"] = duration_ms
            return result

        except Exception as e:
            duration_ms = int((datetime.utcnow() - start_time).total_seconds() * 1000)
            return {
                "success": False,
                "error": str(e),
                "duration_ms": duration_ms,
            }

    def _create_task(self, args: dict) -> dict:
        """Create a new task."""
        title = args.get("title", "").strip()
        description = args.get("description")

        if not title:
            return {"success": False, "error": "Title is required"}

        task = self.task_service.create_task(
            db=self.db,
            user_id=self.user_id,
            title=title,
            description=description,
        )

        return {
            "success": True,
            "task": {
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "completed": task.completed,
                "created_at": task.created_at.isoformat(),
            },
        }

    def _list_tasks(self, args: dict) -> dict:
        """List user's tasks with optional filtering."""
        completed_filter = args.get("completed")
        limit = min(args.get("limit", 20), 100)

        tasks, total = self.task_service.get_tasks(
            db=self.db,
            user_id=self.user_id,
            page=1,
            page_size=limit,
            completed=completed_filter,
        )

        return {
            "success": True,
            "tasks": [
                {
                    "id": t.id,
                    "title": t.title,
                    "description": t.description,
                    "completed": t.completed,
                    "created_at": t.created_at.isoformat(),
                }
                for t in tasks
            ],
            "total_count": total,
        }

    def _mark_complete(self, args: dict) -> dict:
        """Mark a task as completed."""
        task_id = args.get("task_id")

        if task_id is None:
            return {"success": False, "error": "task_id is required"}

        # Convert string to int if needed
        task_id = int(task_id) if isinstance(task_id, str) else task_id

        task = self.task_service.update_task(
            db=self.db,
            user_id=self.user_id,
            task_id=task_id,
            completed=True,
        )

        if not task:
            return {"success": False, "error": f"Task {task_id} not found"}

        return {
            "success": True,
            "task": {
                "id": task.id,
                "title": task.title,
                "completed": task.completed,
            },
        }

    def _update_task(self, args: dict) -> dict:
        """Update a task's details."""
        task_id = args.get("task_id")
        title = args.get("title")
        description = args.get("description")

        if task_id is None:
            return {"success": False, "error": "task_id is required"}

        # Convert string to int if needed
        task_id = int(task_id) if isinstance(task_id, str) else task_id

        if title is None and description is None:
            return {"success": False, "error": "At least title or description must be provided"}

        task = self.task_service.update_task(
            db=self.db,
            user_id=self.user_id,
            task_id=task_id,
            title=title,
            description=description,
        )

        if not task:
            return {"success": False, "error": f"Task {task_id} not found"}

        return {
            "success": True,
            "task": {
                "id": task.id,
                "title": task.title,
                "description": task.description,
            },
        }

    def _delete_task(self, args: dict) -> dict:
        """Delete a task."""
        task_id = args.get("task_id")

        if task_id is None:
            return {"success": False, "error": "task_id is required"}

        # Convert string to int if needed
        task_id = int(task_id) if isinstance(task_id, str) else task_id

        success = self.task_service.delete_task(
            db=self.db,
            user_id=self.user_id,
            task_id=task_id,
        )

        if not success:
            return {"success": False, "error": f"Task {task_id} not found"}

        return {
            "success": True,
            "deleted_task_id": task_id,
        }
