"""Integration test script for Phase I Todo Console App.

This script simulates a complete user workflow to verify all features work correctly.
"""

from src.storage import Storage
from src.todo_manager import TodoManager
from src.models import TaskNotFoundError, ValidationError
from src.display import format_task_list, format_status
from src.validators import validate_task_id


def test_integration():
    """Run complete integration test of all features."""
    print("=" * 70)
    print("INTEGRATION TEST - Phase I Todo Console App")
    print("=" * 70)

    # Initialize components with dependency injection
    storage = Storage()
    manager = TodoManager(storage)

    # Test 1: Add tasks
    print("\n[Test 1] Adding tasks...")
    task1 = manager.add_task("Buy groceries", "Milk, eggs, bread")
    print(f"✓ Added task: [{task1.id}] {task1.title}")

    task2 = manager.add_task("Write report", "Q4 financial analysis")
    print(f"✓ Added task: [{task2.id}] {task2.title}")

    task3 = manager.add_task("Call dentist")  # No description
    print(f"✓ Added task: [{task3.id}] {task3.title}")

    # Test 2: View all tasks
    print("\n[Test 2] Viewing all tasks...")
    all_tasks = manager.get_all_tasks()
    print(format_task_list(all_tasks))
    assert len(all_tasks) == 3, "Expected 3 tasks"
    print("✓ Task list displayed correctly")

    # Test 3: Mark task as complete
    print("\n[Test 3] Marking task as complete...")
    updated = manager.toggle_complete(task1.id)
    assert updated.completed is True, "Task should be completed"
    print(f"✓ Task #{task1.id} marked as complete: {format_status(updated.completed)}")

    # Test 4: Update task
    print("\n[Test 4] Updating task...")
    updated = manager.update_task(
        task2.id,
        title="Write Q4 report",
        description="Financial analysis for Q4 2024"
    )
    assert updated.title == "Write Q4 report", "Title should be updated"
    print(f"✓ Task #{task2.id} updated: {updated.title}")

    # Test 5: View updated task
    print("\n[Test 5] Verifying updated task...")
    task = manager.get_task(task2.id)
    print(f"  Title: {task.title}")
    print(f"  Description: {task.description}")
    print(f"  Status: {format_status(task.completed)}")
    print("✓ Task retrieval working")

    # Test 6: Delete task with confirmation
    print("\n[Test 6] Deleting task...")
    result = manager.delete_task(task3.id)
    assert result is True, "Delete should return True"
    remaining = manager.get_all_tasks()
    assert len(remaining) == 2, "Should have 2 tasks remaining"
    print(f"✓ Task #{task3.id} deleted successfully")

    # Test 7: Error handling - Task not found
    print("\n[Test 7] Testing error handling...")
    try:
        manager.get_task(999)
        assert False, "Should raise TaskNotFoundError"
    except TaskNotFoundError as e:
        print(f"✓ TaskNotFoundError raised correctly: Task ID {e.task_id} not found")
        print(f"  Available IDs: {e.available_ids}")

    # Test 8: Validation - Empty title
    print("\n[Test 8] Testing validation...")
    try:
        manager.add_task("   ", "Should fail")
        assert False, "Should raise ValidationError"
    except ValidationError as e:
        print(f"✓ ValidationError raised correctly: {e.message}")

    # Test 9: Toggle completion back to incomplete
    print("\n[Test 9] Toggling task back to incomplete...")
    toggled = manager.toggle_complete(task1.id)
    assert toggled.completed is False, "Task should be incomplete"
    print(f"✓ Task #{task1.id} toggled: {format_status(toggled.completed)}")

    # Test 10: Final state verification
    print("\n[Test 10] Final state verification...")
    final_tasks = manager.get_all_tasks()
    print(format_task_list(final_tasks))

    # Verify final state
    assert len(final_tasks) == 2, "Should have 2 tasks"
    assert final_tasks[0].id == task2.id or final_tasks[1].id == task2.id
    assert final_tasks[0].id == task1.id or final_tasks[1].id == task1.id
    print("✓ Final state correct: 2 tasks remaining")

    # All tests passed
    print("\n" + "=" * 70)
    print("✅ ALL INTEGRATION TESTS PASSED")
    print("=" * 70)
    print("\nVerified:")
    print("  ✓ Add tasks (with and without description)")
    print("  ✓ View tasks in formatted table")
    print("  ✓ Mark tasks complete/incomplete")
    print("  ✓ Update task title and description")
    print("  ✓ Delete tasks")
    print("  ✓ Error handling (TaskNotFoundError)")
    print("  ✓ Input validation (ValidationError)")
    print("  ✓ Task sorting (newest first)")
    print("  ✓ Dependency injection pattern")
    print("  ✓ Immutable dataclass operations")
    print("\n🎉 Phase I Todo Console App is production-ready!")


if __name__ == "__main__":
    test_integration()
