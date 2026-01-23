# Quick Start Guide: Phase I Todo Console App

**Version**: Phase I (In-Memory)
**Date**: 2026-01-02
**Audience**: End users, developers

## Prerequisites

Before using the Todo Console App, ensure you have:

1. **Python 3.13 or higher** installed
   ```bash
   python3 --version  # Should show 3.13.0 or higher
   ```

2. **UV package manager** installed (optional but recommended)
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

3. **Terminal/Console** with UTF-8 support
   - Windows: Windows Terminal, PowerShell, or WSL2
   - macOS: Terminal.app or iTerm2
   - Linux: GNOME Terminal, Konsole, or xterm

---

## Installation

### Method 1: Using UV (Recommended)

```bash
# Navigate to project directory
cd phase1

# Install dependencies (none for Phase I, but sets up environment)
uv sync

# Run the application
uv run python src/main.py
```

### Method 2: Using Standard Python

```bash
# Navigate to project directory
cd phase1

# Run the application directly
python3 src/main.py
```

---

## First Launch

When you first launch the app, you'll see:

```text
=== Todo Console App ===

⚠️  WARNING: Tasks are stored in memory only.
    All tasks will be lost when you exit the application.

No tasks yet. Add your first task to get started!

=== Main Menu ===
1. Add Task
2. View Tasks
3. Update Task
4. Mark Complete/Incomplete
5. Delete Task
6. Exit

Select an option (1-6):
```

---

## Basic Usage

### Adding Your First Task

1. Select option **1** (Add Task)
2. Enter a title when prompted: `Buy groceries`
3. Enter a description (optional, press Enter to skip): `Milk, eggs, bread`
4. See confirmation: `✓ Task added successfully: [1] Buy groceries`

**Example**:
```text
Select an option (1-6): 1

Enter task title: Buy groceries
Enter task description (optional, press Enter to skip): Milk, eggs, bread

✓ Task added successfully: [1] Buy groceries
```

### Viewing All Tasks

1. Select option **2** (View Tasks)
2. See all tasks in a formatted table

**Example**:
```text
Select an option (1-6): 2

=== All Tasks (3 total) ===
┌────┬────────┬─────────────────────┬────────────────────────┐
│ ID │ Status │ Title               │ Description            │
├────┼────────┼─────────────────────┼────────────────────────┤
│ 3  │   ✗    │ Call dentist        │ Schedule appointment   │
│ 2  │   ✓    │ Finish project      │ Submit by Friday       │
│ 1  │   ✗    │ Buy groceries       │ Milk, eggs, bread      │
└────┴────────┴─────────────────────┴────────────────────────┘

Legend: ✓ = Complete, ✗ = Incomplete
```

### Marking a Task as Complete

1. Select option **4** (Mark Complete/Incomplete)
2. Enter the task ID: `1`
3. See confirmation: `✓ Task #1 marked as complete`

**Example**:
```text
Select an option (1-6): 4

Enter task ID to toggle: 1

✓ Task #1 marked as complete
```

### Updating a Task

1. Select option **3** (Update Task)
2. Enter the task ID: `1`
3. Enter new title (or press Enter to keep current): `Buy groceries at Whole Foods`
4. Enter new description (or press Enter to keep current):
5. See confirmation: `✓ Task #1 updated successfully`

**Example**:
```text
Select an option (1-6): 3

Enter task ID to update: 1
Current title: Buy groceries
New title (press Enter to keep current): Buy groceries at Whole Foods
Current description: Milk, eggs, bread
New description (press Enter to keep current):

✓ Task #1 updated successfully
```

### Deleting a Task

1. Select option **5** (Delete Task)
2. Enter the task ID: `2`
3. Confirm deletion: `y`
4. See confirmation: `✓ Task #2 deleted successfully`

**Example**:
```text
Select an option (1-6): 5

Enter task ID to delete: 2
Are you sure you want to delete task #2? (y/n): y

✓ Task #2 deleted successfully
```

### Exiting the App

**Method 1**: Select option **6** (Exit)
```text
Select an option (1-6): 6

Goodbye! Your tasks have been lost (in-memory storage).
```

**Method 2**: Press **Ctrl+C**
```text
^C
Goodbye! Your tasks have been lost (in-memory storage).
```

---

## Common Tasks

### Task 1: Daily Todo List

**Goal**: Manage today's tasks

1. Add 3 tasks for the day
   ```
   1. Add Task → "Buy groceries" → "Milk, eggs, bread"
   2. Add Task → "Finish report" → "Submit by 5 PM"
   3. Add Task → "Call dentist" → "Schedule appointment"
   ```

2. View tasks to see your list
   ```
   2. View Tasks
   ```

3. Mark completed tasks
   ```
   4. Mark Complete/Incomplete → Enter ID of completed task
   ```

4. Exit when done
   ```
   6. Exit
   ```

### Task 2: Weekly Planning

**Goal**: Plan tasks for the week

1. Add tasks for each day
   ```
   Monday: "Team meeting" → "9 AM, Room 205"
   Tuesday: "Code review" → "Submit PR #42"
   Wednesday: "Client call" → "2 PM, Zoom link in email"
   Thursday: "Testing sprint" → "QA environment"
   Friday: "Sprint retrospective" → "3 PM, all hands"
   ```

2. Mark tasks complete as you finish them

3. Review remaining tasks at end of week
   ```
   2. View Tasks
   ```

### Task 3: Shopping List

**Goal**: Create and manage shopping list

1. Add items as tasks
   ```
   "Buy milk" → "2 gallons, 2%"
   "Buy eggs" → "1 dozen, organic"
   "Buy bread" → "Whole wheat, 2 loaves"
   ```

2. Mark items complete as you add them to cart

3. Review list before checkout
   ```
   2. View Tasks
   ```

---

## Tips and Tricks

### Tip 1: Use Descriptive Titles

**Good**: "Buy groceries at Whole Foods"
**Bad**: "Shopping"

Descriptive titles help you quickly identify tasks when viewing the list.

### Tip 2: Use Descriptions for Details

Store additional context in descriptions:
- Due dates: "Submit by Friday, 5 PM"
- Locations: "At the dentist on Main Street"
- Notes: "Bring laptop and charger"

### Tip 3: Keep Titles Short

Aim for 3-7 words in titles. Use descriptions for longer details.

**Good**: "Finish project report"
**Bad**: "Finish the quarterly project report and submit it to the manager by Friday at 5 PM"

### Tip 4: Review Tasks Regularly

Use option 2 (View Tasks) frequently to stay on track.

### Tip 5: Delete Completed Tasks

Once tasks are done, delete them to keep your list focused on active work.

---

## Error Messages and Solutions

### Error: "Title cannot be empty or whitespace-only"

**Cause**: You didn't enter a title or entered only spaces

**Solution**: Enter a valid title with at least 1 character
```text
Enter task title: Buy milk  # ✓ Valid
Enter task title:           # ✗ Invalid (empty)
Enter task title:    # ✗ Invalid (whitespace only)
```

### Error: "Task ID 99 not found"

**Cause**: You entered an ID that doesn't exist

**Solution**: Use option 2 (View Tasks) to see available task IDs
```text
Available task IDs: 1, 2, 3, 5, 8
Use 'View Tasks' to see all tasks.
```

### Error: "Invalid task ID. Please enter a number"

**Cause**: You entered text instead of a number for task ID

**Solution**: Enter a numeric ID
```text
Enter task ID: five  # ✗ Invalid (text)
Enter task ID: 5     # ✓ Valid (number)
```

### Warning: "Description truncated to 1000 characters"

**Cause**: Your description exceeded 1000 characters

**Effect**: Description was automatically shortened to 1000 characters

**Solution**: Keep descriptions concise or split into multiple tasks

---

## Limitations (Phase I)

### Data Persistence

**Limitation**: All tasks are lost when you exit the app

**Workaround**: Manually copy important tasks to a text file before exiting

**Future**: Phase II will add file-based persistence

### No Search or Filter

**Limitation**: Cannot search tasks by keyword or filter by status

**Workaround**: Use option 2 (View Tasks) and manually scan the list

**Future**: Phase II will add search and filtering

### No Due Dates

**Limitation**: Cannot set deadlines or due dates

**Workaround**: Include due dates in task descriptions (e.g., "Submit by Friday, 5 PM")

**Future**: Phase II will add due date support

### No Categories or Tags

**Limitation**: Cannot organize tasks into categories or apply tags

**Workaround**: Use title prefixes (e.g., "Work: Finish report", "Personal: Buy groceries")

**Future**: Phase II will add categories and tags

---

## Frequently Asked Questions (FAQ)

### Q: How do I save my tasks?

**A**: Phase I does not support saving tasks. All tasks are lost when you exit. Phase II will add file-based persistence.

### Q: Can I use this on Windows?

**A**: Yes, on Windows WSL2 (Ubuntu), Windows Terminal, or PowerShell. Ensure UTF-8 encoding is enabled.

### Q: Why are my tasks in reverse order?

**A**: Tasks are displayed newest-first (reverse chronological order). This is by design - most recent tasks appear at the top.

### Q: Can I reorder tasks manually?

**A**: No, tasks are always sorted by creation time (newest first). Phase II may add custom sorting.

### Q: What happens if I enter special characters in titles?

**A**: All printable characters are allowed in titles and descriptions. Unicode is supported (e.g., emojis, accented characters).

### Q: Can multiple people use this app at the same time?

**A**: No, Phase I is single-user only. Each user should run their own instance of the app.

### Q: How many tasks can I create?

**A**: The app supports up to 1000 tasks without performance degradation. Beyond 1000, performance may degrade slightly.

### Q: Can I undo a deletion?

**A**: No, deletions are permanent in Phase I. Always confirm before deleting (you'll be prompted).

---

## Troubleshooting

### App Won't Start

**Symptoms**: Error message when running `python3 src/main.py`

**Solutions**:
1. Check Python version: `python3 --version` (must be 3.13+)
2. Ensure you're in the correct directory: `cd phase1`
3. Check file exists: `ls src/main.py`

### Unicode Characters Not Displaying

**Symptoms**: Status icons (✓/✗) show as "?" or boxes

**Solutions**:
1. Ensure terminal supports UTF-8
2. Set encoding: `export PYTHONIOENCODING=utf-8`
3. Use a modern terminal (Windows Terminal, iTerm2, GNOME Terminal)

### Ctrl+C Not Working

**Symptoms**: Pressing Ctrl+C doesn't exit the app

**Solutions**:
1. Try option 6 (Exit) from main menu
2. Close terminal window
3. Check signal handling implementation

### Performance Issues

**Symptoms**: App feels slow, operations take > 1 second

**Solutions**:
1. Check task count (should be < 1000 for best performance)
2. Delete unnecessary tasks
3. Restart the app to clear memory

---

## Getting Help

### In-App Help

Press option **6** to exit, then run with `--help` flag:
```bash
python3 src/main.py --help
```

### Documentation

- **Feature Specification**: `/phase1/specs/001-todo-console-app/spec.md`
- **Implementation Plan**: `/specs/001-phase1-todo-console/plan.md`
- **Data Model**: `/specs/001-phase1-todo-console/data-model.md`

### Reporting Issues

If you encounter bugs or have feature requests:
1. Check the specification to confirm expected behavior
2. Document steps to reproduce the issue
3. Report to development team with error messages

---

## Next Steps

Once you're comfortable with the basics:

1. **Experiment with edge cases**: Try empty descriptions, long titles, invalid IDs
2. **Test performance**: Add 100 tasks and see how the app performs
3. **Explore error messages**: Intentionally trigger errors to see helpful messages
4. **Plan for Phase II**: Think about features you'd like to see (persistence, search, etc.)

---

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| **Ctrl+C** | Exit application immediately |
| **Enter** | Submit current input |
| **Ctrl+L** | Clear screen (terminal-dependent) |

---

## Version History

- **Phase I (2026-01-02)**: Initial release with in-memory storage
  - Basic CRUD operations (Create, Read, Update, Delete)
  - Numbered menu interface
  - Task status tracking (complete/incomplete)
  - Input validation and error handling

---

**Enjoy using the Todo Console App!**

For questions or feedback, refer to the project documentation or contact the development team.
