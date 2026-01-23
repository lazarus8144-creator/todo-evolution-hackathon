"""Main entry point for Todo Console App.

This module initializes all components and starts the CLI.

[Task: T-031, T-032] Main entry point with dependency injection
"""

import signal
import sys

from src.storage import Storage
from src.todo_manager import TodoManager
from src.cli import CLI


def signal_handler(sig, frame) -> None:
    """Handle Ctrl+C gracefully.

    Args:
        sig: Signal number
        frame: Current stack frame
    """
    print("\n\nGoodbye! Your tasks have been lost (in-memory storage).")
    sys.exit(0)


def main() -> None:
    """Main entry point with dependency injection."""
    # Register signal handler for Ctrl+C
    signal.signal(signal.SIGINT, signal_handler)

    # Initialize components with dependency injection
    storage = Storage()
    manager = TodoManager(storage)
    cli = CLI(manager)

    # Run the application
    cli.run()


if __name__ == "__main__":
    main()
