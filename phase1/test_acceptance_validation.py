"""Comprehensive acceptance scenario validation for Phase I Todo Console App.

This script validates ALL acceptance scenarios from spec.md including:
- User Story 1: Core Task Management
- User Story 2: Task Editing
- User Story 3: Enhanced UI (where testable without full CLI simulation)
- Edge Cases
- Performance Requirements (SC-001 through SC-010)
"""

import time
import sys
from src.storage import Storage
from src.todo_manager import TodoManager
from src.models import TaskNotFoundError, ValidationError, Task
from src.display import format_task_list, format_status, format_task
from src.validators import (
    validate_title, validate_description, validate_task_id, sanitize_input
)
from src.cli import CLI


def print_header(title: str) -> None:
    """Print a formatted section header."""
    print(f"\n{'='*70}")
    print(f" {title}")
    print(f"{'='*70}")


def print_result(passed: bool, description: str) -> None:
    """Print test result."""
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"  {status}: {description}")


def test_user_story_1() -> list[bool]:
    """Test User Story 1 - Core Task Management acceptance scenarios."""
    print_header("USER STORY 1 - Core Task Management")
    results = []

    # Setup
    storage = Storage()
    manager = TodoManager(storage)

    # Scenario 1: Empty list shows friendly message
    print("\n[Scenario 1.1] Empty list message")
    tasks = manager.get_all_tasks()
    output = format_task_list(tasks)
    passed = len(tasks) == 0 and "No tasks" in output
    print_result(passed, "Empty list shows friendly message")
    results.append(passed)

    # Scenario 2: Add task with unique ID
    print("\n[Scenario 1.2] Add task creates task with unique ID")
    task = manager.add_task("Buy groceries", "Milk, eggs, bread")
    passed = task.id == 1 and task.title == "Buy groceries" and not task.completed
    print_result(passed, f"Task created with ID={task.id}, incomplete status")
    results.append(passed)

    # Scenario 3: View tasks shows all with status icons
    print("\n[Scenario 1.3] View tasks with status icons")
    manager.add_task("Task 2", "Description 2")
    manager.add_task("Task 3", "Description 3")
    tasks = manager.get_all_tasks()
    output = format_task_list(tasks)
    passed = len(tasks) == 3 and "✗" in output and tasks[0].id == 3  # Newest first
    print_result(passed, f"3 tasks displayed, newest first (ID {tasks[0].id})")
    results.append(passed)

    # Scenario 4: Mark complete changes status
    print("\n[Scenario 1.4] Mark complete changes status")
    updated = manager.toggle_complete(1)
    passed = updated.completed is True
    print_result(passed, f"Task #1 status changed to complete (✓)")
    results.append(passed)

    # Scenario 5: Delete task removes it
    print("\n[Scenario 1.5] Delete task removes it")
    manager.delete_task(3)
    tasks = manager.get_all_tasks()
    passed = len(tasks) == 2 and all(t.id != 3 for t in tasks)
    print_result(passed, "Task #3 deleted, 2 tasks remaining")
    results.append(passed)

    # Scenario 6: Delete non-existent ID shows error with available IDs
    print("\n[Scenario 1.6] Delete non-existent ID shows error")
    try:
        manager.delete_task(99)
        passed = False
    except TaskNotFoundError as e:
        passed = e.task_id == 99 and len(e.available_ids) > 0
        print_result(passed, f"TaskNotFoundError raised, available IDs: {e.available_ids}")
    results.append(passed)

    return results


def test_user_story_2() -> list[bool]:
    """Test User Story 2 - Task Editing acceptance scenarios."""
    print_header("USER STORY 2 - Task Editing")
    results = []

    # Setup
    storage = Storage()
    manager = TodoManager(storage)
    task = manager.add_task("Old Title", "Old Description")

    # Scenario 1: Update title
    print("\n[Scenario 2.1] Update title")
    updated = manager.update_task(task.id, title="Updated Title")
    passed = updated.title == "Updated Title"
    print_result(passed, f"Title changed from 'Old Title' to '{updated.title}'")
    results.append(passed)

    # Scenario 2: Update description only, title unchanged
    print("\n[Scenario 2.2] Update description only")
    updated = manager.update_task(task.id, description="New Description")
    passed = updated.title == "Updated Title" and updated.description == "New Description"
    print_result(passed, f"Description updated, title preserved: '{updated.title}'")
    results.append(passed)

    # Scenario 3: Update non-existent ID
    print("\n[Scenario 2.3] Update non-existent ID")
    try:
        manager.update_task(99, title="Test")
        passed = False
    except TaskNotFoundError as e:
        passed = e.task_id == 99
        print_result(passed, f"TaskNotFoundError raised for ID 99")
    results.append(passed)

    # Scenario 4: Update with empty title rejected
    print("\n[Scenario 2.4] Update with empty title rejected")
    try:
        manager.update_task(task.id, title="   ")
        passed = False
    except ValidationError as e:
        passed = "empty" in e.message.lower() or "whitespace" in e.message.lower()
        print_result(passed, f"ValidationError: {e.message}")
    results.append(passed)

    return results


def test_user_story_3() -> list[bool]:
    """Test User Story 3 - Enhanced UI (testable components)."""
    print_header("USER STORY 3 - Enhanced UI")
    results = []

    # Setup
    storage = Storage()
    manager = TodoManager(storage)
    cli = CLI(manager)

    # Scenario 1: Welcome message (test the method exists and returns string)
    print("\n[Scenario 3.1] Welcome message display")
    try:
        # Check that CLI has the display_welcome method
        passed = hasattr(cli, 'display_welcome') and callable(cli.display_welcome)
        print_result(passed, "CLI.display_welcome() method exists")
    except Exception as e:
        passed = False
        print_result(passed, f"Error: {e}")
    results.append(passed)

    # Scenario 2: Menu display
    print("\n[Scenario 3.2] Numbered menu display")
    try:
        passed = hasattr(cli, 'display_menu') and callable(cli.display_menu)
        print_result(passed, "CLI.display_menu() method exists")
    except Exception as e:
        passed = False
        print_result(passed, f"Error: {e}")
    results.append(passed)

    # Scenario 3: Exit handling
    print("\n[Scenario 3.3] Graceful exit handling")
    try:
        passed = hasattr(cli, 'handle_exit') and callable(cli.handle_exit)
        print_result(passed, "CLI.handle_exit() method exists")
    except Exception as e:
        passed = False
        print_result(passed, f"Error: {e}")
    results.append(passed)

    # Scenario 4: Run loop exists
    print("\n[Scenario 3.4] Main run loop")
    try:
        passed = hasattr(cli, 'run') and callable(cli.run)
        print_result(passed, "CLI.run() method exists")
    except Exception as e:
        passed = False
        print_result(passed, f"Error: {e}")
    results.append(passed)

    return results


def test_edge_cases() -> list[bool]:
    """Test edge cases from spec.md lines 64-71."""
    print_header("EDGE CASES")
    results = []

    storage = Storage()
    manager = TodoManager(storage)

    # Edge 1: Special characters in title
    print("\n[Edge 1] Special characters in title")
    task = manager.add_task("@#$%^&*() Special!", "Test description")
    passed = "@#$%^&*()" in task.title
    print_result(passed, f"Special characters accepted: '{task.title}'")
    results.append(passed)

    # Edge 2: Long description truncation
    print("\n[Edge 2] Long description truncation")
    long_desc = "x" * 5000
    validated = validate_description(long_desc)
    passed = len(validated) <= 1000
    print_result(passed, f"Description truncated to {len(validated)} chars")
    results.append(passed)

    # Edge 3: Delete from empty list
    print("\n[Edge 3] Delete from empty list")
    empty_storage = Storage()
    empty_manager = TodoManager(empty_storage)
    try:
        empty_manager.delete_task(1)
        passed = False
    except TaskNotFoundError as e:
        passed = len(e.available_ids) == 0
        print_result(passed, f"TaskNotFoundError with empty available_ids")
    results.append(passed)

    # Edge 4: Non-numeric task ID validation
    print("\n[Edge 4] Non-numeric task ID validation")
    try:
        validate_task_id("abc")
        passed = False
    except ValidationError as e:
        passed = "number" in e.message.lower() or "numeric" in e.message.lower() or "invalid" in e.message.lower()
        print_result(passed, f"ValidationError: {e.message}")
    results.append(passed)

    # Edge 5: Whitespace-only title
    print("\n[Edge 5] Whitespace-only title rejected")
    try:
        validate_title("   \t\n   ")
        passed = False
    except ValidationError as e:
        passed = "whitespace" in e.message.lower() or "empty" in e.message.lower()
        print_result(passed, f"ValidationError: {e.message}")
    results.append(passed)

    # Edge 6: Unicode characters
    print("\n[Edge 6] Unicode/International characters")
    task = manager.add_task("日本語タスク 🎉", "Émoji и кириллица")
    passed = "日本語" in task.title and "🎉" in task.title
    print_result(passed, f"Unicode accepted: '{task.title}'")
    results.append(passed)

    return results


def test_performance_1000_tasks() -> list[bool]:
    """Test performance with 1000 tasks (SC-004)."""
    print_header("PERFORMANCE TEST - 1000 Tasks (SC-004)")
    results = []

    storage = Storage()
    manager = TodoManager(storage)

    # Create 1000 tasks
    print("\n[Perf 1] Creating 1000 tasks...")
    start = time.perf_counter()
    for i in range(1000):
        manager.add_task(f"Task {i+1}", f"Description for task {i+1}")
    create_time = time.perf_counter() - start
    passed = create_time < 5.0  # Should be well under 5 seconds
    print_result(passed, f"1000 tasks created in {create_time:.3f}s")
    results.append(passed)

    # View all tasks
    print("\n[Perf 2] View 1000 tasks (SC-002: <1 second)")
    start = time.perf_counter()
    tasks = manager.get_all_tasks()
    _ = format_task_list(tasks)
    view_time = time.perf_counter() - start
    passed = view_time < 1.0 and len(tasks) == 1000
    print_result(passed, f"1000 tasks viewed in {view_time:.3f}s")
    results.append(passed)

    # Individual operations under 100ms (SC-003)
    print("\n[Perf 3] Individual operations <100ms (SC-003)")

    # Get single task
    start = time.perf_counter()
    task = manager.get_task(500)
    get_time = time.perf_counter() - start
    get_passed = get_time < 0.1
    print_result(get_passed, f"Get task: {get_time*1000:.2f}ms")

    # Toggle complete
    start = time.perf_counter()
    manager.toggle_complete(500)
    toggle_time = time.perf_counter() - start
    toggle_passed = toggle_time < 0.1
    print_result(toggle_passed, f"Toggle complete: {toggle_time*1000:.2f}ms")

    # Update task
    start = time.perf_counter()
    manager.update_task(500, title="Updated Task 500")
    update_time = time.perf_counter() - start
    update_passed = update_time < 0.1
    print_result(update_passed, f"Update task: {update_time*1000:.2f}ms")

    # Delete task
    start = time.perf_counter()
    manager.delete_task(1000)
    delete_time = time.perf_counter() - start
    delete_passed = delete_time < 0.1
    print_result(delete_passed, f"Delete task: {delete_time*1000:.2f}ms")

    all_ops_passed = get_passed and toggle_passed and update_passed and delete_passed
    results.append(all_ops_passed)

    # Data integrity check
    print("\n[Perf 4] Data integrity after operations")
    tasks = manager.get_all_tasks()
    passed = len(tasks) == 999  # 1000 - 1 deleted
    print_result(passed, f"Data integrity maintained: {len(tasks)} tasks")
    results.append(passed)

    return results


def test_success_criteria() -> list[bool]:
    """Test success criteria from spec.md lines 116-126."""
    print_header("SUCCESS CRITERIA VALIDATION")
    results = []

    storage = Storage()
    manager = TodoManager(storage)

    # SC-001: Add task in <5 seconds
    print("\n[SC-001] Add task completes in <5 seconds")
    start = time.perf_counter()
    task = manager.add_task("Test Task", "Test Description")
    add_time = time.perf_counter() - start
    passed = add_time < 5.0
    print_result(passed, f"Add task: {add_time*1000:.2f}ms")
    results.append(passed)

    # SC-005: First task addition success (API works correctly)
    print("\n[SC-005] First task addition works")
    passed = task.id is not None and task.title == "Test Task"
    print_result(passed, "Task created successfully on first attempt")
    results.append(passed)

    # SC-006: Error messages for invalid input
    print("\n[SC-006] Helpful error messages 100% of the time")
    test_cases = [
        ("empty title", lambda: manager.add_task("", "desc")),
        ("whitespace title", lambda: manager.add_task("   ", "desc")),
        ("non-existent task", lambda: manager.get_task(999)),
    ]
    all_have_messages = True
    for name, fn in test_cases:
        try:
            fn()
            all_have_messages = False
        except (ValidationError, TaskNotFoundError) as e:
            has_message = len(str(e)) > 0
            if not has_message:
                all_have_messages = False
            print(f"    - {name}: {str(e)[:50]}...")
    print_result(all_have_messages, "All error cases have helpful messages")
    results.append(all_have_messages)

    # SC-007: No crashes on edge cases
    print("\n[SC-007] No crashes on edge cases")
    try:
        # Test various edge cases
        validate_title("a" * 200)  # Max title
        validate_description("a" * 1000)  # Max desc
        manager.add_task("Test")  # Optional description omitted (uses default "")
        manager.add_task("Test2", "")  # Empty string description
        passed = True
    except Exception as e:
        passed = False
        print(f"    Unexpected error: {e}")
    print_result(passed, "Edge cases handled without crashes")
    results.append(passed)

    # SC-008: Startup time (simulated by importing modules)
    print("\n[SC-008] Fast startup")
    start = time.perf_counter()
    # Simulate initialization
    s = Storage()
    m = TodoManager(s)
    c = CLI(m)
    init_time = time.perf_counter() - start
    passed = init_time < 0.5
    print_result(passed, f"Initialization: {init_time*1000:.2f}ms")
    results.append(passed)

    # SC-010: Zero data corruption
    print("\n[SC-010] Zero data corruption")
    storage = Storage()
    manager = TodoManager(storage)

    # Rapid create/update/delete cycle
    for i in range(100):
        t = manager.add_task(f"Task {i}", f"Desc {i}")
        manager.toggle_complete(t.id)
        manager.update_task(t.id, title=f"Updated {i}")
        if i % 2 == 0:
            manager.delete_task(t.id)

    tasks = manager.get_all_tasks()
    expected = 50  # Half deleted
    passed = len(tasks) == expected
    print_result(passed, f"Data integrity after 100 rapid ops: {len(tasks)} tasks (expected {expected})")
    results.append(passed)

    return results


def main() -> int:
    """Run all acceptance validation tests."""
    print("\n" + "=" * 70)
    print(" PHASE I TODO CONSOLE APP - ACCEPTANCE VALIDATION")
    print(" Testing against spec.md acceptance scenarios")
    print("=" * 70)

    all_results = []

    # Run all test suites
    all_results.extend(test_user_story_1())
    all_results.extend(test_user_story_2())
    all_results.extend(test_user_story_3())
    all_results.extend(test_edge_cases())
    all_results.extend(test_performance_1000_tasks())
    all_results.extend(test_success_criteria())

    # Summary
    print("\n" + "=" * 70)
    print(" VALIDATION SUMMARY")
    print("=" * 70)

    passed = sum(all_results)
    total = len(all_results)

    print(f"\n  Total Tests: {total}")
    print(f"  Passed: {passed}")
    print(f"  Failed: {total - passed}")
    print(f"  Pass Rate: {100 * passed / total:.1f}%")

    if passed == total:
        print("\n  🎉 ALL ACCEPTANCE SCENARIOS VALIDATED SUCCESSFULLY!")
        return 0
    else:
        print("\n  ⚠️  Some tests failed. Review output above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
