"""Command-line interface for Todo Console App.

This module handles user interaction, input/output, and command routing.

[Task: T-025 through T-042] CLI implementation with menu system
"""

from src.todo_manager import TodoManager
from src.display import format_task_list
from src.models import TaskNotFoundError, ValidationError
from src.validators import validate_task_id


class CLI:
    """Command-line interface controller.

    Attributes:
        _manager: TodoManager instance (injected dependency)
    """

    def __init__(self, manager: TodoManager) -> None:
        """Initialize CLI with TodoManager dependency.

        Args:
            manager: TodoManager instance for task operations
        """
        self._manager = manager
        self._running = True

    def display_welcome(self) -> None:
        """Display welcome message with data loss warning."""
        print("\n" + "=" * 70)
        print("   TODO CONSOLE APP - Phase I")
        print("=" * 70)
        print("\n⚠️  WARNING: Tasks are stored in memory only.")
        print("   All tasks will be lost when you exit the application.\n")

    def display_menu(self) -> None:
        """Display main menu with numbered options."""
        print("\n" + "=" * 70)
        print("MAIN MENU")
        print("=" * 70)
        print("1. Add Task")
        print("2. View Tasks")
        print("3. Update Task")
        print("4. Mark Complete/Incomplete")
        print("5. Delete Task")
        print("6. Exit")
        print("=" * 70)

    def display_goodbye(self) -> None:
        """Display goodbye message."""
        print("\n" + "=" * 70)
        print("Goodbye! Your tasks have been lost (in-memory storage).")
        print("=" * 70 + "\n")

    def handle_add_task(self) -> None:
        """Handle add task operation with input prompts."""
        try:
            print("\n--- Add New Task ---")
            title = input("Enter task title: ").strip()
            description = input("Enter task description (optional): ").strip()

            task = self._manager.add_task(title, description)
            print(f"\n✓ Task added successfully: [{task.id}] {task.title}")

        except ValidationError as e:
            print(f"\n✗ Error: {e.message}")
            print("Please try again with valid input.")

    def handle_view_tasks(self) -> None:
        """Handle view tasks operation with formatting."""
        print("\n--- All Tasks ---")
        tasks = self._manager.get_all_tasks()
        print(format_task_list(tasks))

    def handle_update_task(self) -> None:
        """Handle update task operation with prompts."""
        try:
            print("\n--- Update Task ---")
            task_id_input = input("Enter task ID to update: ")
            task_id = validate_task_id(task_id_input)

            task = self._manager.get_task(task_id)
            print(f"Current title: {task.title}")
            print(f"Current description: {task.description}")

            new_title = input("New title (press Enter to keep current): ").strip()
            new_desc = input(
                "New description (press Enter to keep current): "
            ).strip()

            title_to_use = new_title if new_title else None
            desc_to_use = new_desc if new_desc else None

            updated = self._manager.update_task(task_id, title_to_use, desc_to_use)
            print(f"\n✓ Task #{updated.id} updated successfully")

        except (TaskNotFoundError, ValidationError) as e:
            self._handle_error(e)

    def handle_delete_task(self) -> None:
        """Handle delete task operation with confirmation."""
        try:
            print("\n--- Delete Task ---")
            task_id_input = input("Enter task ID to delete: ")
            task_id = validate_task_id(task_id_input)

            task = self._manager.get_task(task_id)
            confirm = input(
                f"Delete task #{task_id} '{task.title}'? (y/n): "
            ).lower()

            if confirm == "y":
                self._manager.delete_task(task_id)
                print(f"\n✓ Task #{task_id} deleted successfully")
            else:
                print("\nDeletion cancelled")

        except (TaskNotFoundError, ValidationError) as e:
            self._handle_error(e)

    def handle_toggle_complete(self) -> None:
        """Handle toggle completion status operation."""
        try:
            print("\n--- Toggle Task Completion ---")
            task_id_input = input("Enter task ID to toggle: ")
            task_id = validate_task_id(task_id_input)

            updated = self._manager.toggle_complete(task_id)
            status_text = "complete" if updated.completed else "incomplete"
            print(f"\n✓ Task #{task_id} marked as {status_text}")

        except (TaskNotFoundError, ValidationError) as e:
            self._handle_error(e)

    def handle_exit(self) -> None:
        """Handle application exit."""
        self._running = False

    def _handle_error(self, error: Exception) -> None:
        """Handle and display errors with helpful messages.

        Args:
            error: Exception to handle
        """
        if isinstance(error, TaskNotFoundError):
            print(f"\n✗ Error: Task ID {error.task_id} not found")
            if error.available_ids:
                print(f"Available task IDs: {', '.join(map(str, error.available_ids))}")
            else:
                print("No tasks available. Add a task first.")
            print("Use 'View Tasks' to see all tasks.")
        elif isinstance(error, ValidationError):
            print(f"\n✗ Error: {error.message}")
            print("Please try again with valid input.")
        else:
            print(f"\n✗ Unexpected error: {error}")

    def run(self) -> None:
        """Run the main CLI loop with menu system."""
        self.display_welcome()

        while self._running:
            self.display_menu()

            try:
                choice = input("\nSelect an option (1-6): ").strip()

                if choice == "1":
                    self.handle_add_task()
                elif choice == "2":
                    self.handle_view_tasks()
                elif choice == "3":
                    self.handle_update_task()
                elif choice == "4":
                    self.handle_toggle_complete()
                elif choice == "5":
                    self.handle_delete_task()
                elif choice == "6":
                    self.handle_exit()
                else:
                    print("\n✗ Invalid option. Please select 1-6.")

            except KeyboardInterrupt:
                print("\n")
                self.handle_exit()
            except Exception as e:
                self._handle_error(e)

        self.display_goodbye()
