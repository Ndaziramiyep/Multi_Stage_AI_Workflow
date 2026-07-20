# Multi-Stage AI Workflow Across UX Types

A working example of chaining outputs across three different AI UX
types — **Chat → IDE → CLI** — to go from a plain-English feature
request to tested, working code.

## Problem chosen

Add a "task priority and due-date validation" feature to a small Task
Manager module: creating tasks with a priority and due date, detecting
overdue tasks, and filtering tasks by priority.

## The three stages

| Stage | UX type | Tool example | Input | Output |
|---|---|---|---|---|
| 1 | Chat | ChatGPT / Gemini Chat / Claude Chat | Plain-English feature request | `stage1-chat/output-spec.json` |
| 2 | IDE | VS Code + Copilot / Cursor | The JSON spec | `stage2-ide/task_manager.py` |
| 3 | CLI | Claude Code CLI / Gemini CLI | The spec + the code | `stage3-cli/test_task_manager.py`, `stage3-cli/validation_report.md` |

Each `prompt.txt` inside those folders is the exact prompt used at that
stage, so the workflow can be reproduced with any tool in that UX
category.

## Run it end-to-end

```
python run_workflow.py
```

This re-validates the whole chain in one command: checks the spec is
well-formed, checks the implementation satisfies it, runs the tests, and
prints a single pass/fail result. Requires Python 3.9+ and `pytest`
(`pip install pytest`).

## Documentation

See [docs/WORKFLOW.md](docs/WORKFLOW.md) for the diagram and detailed
step-by-step notes.

## Project layout

```
stage1-chat/     prompt.txt, output-spec.json
stage2-ide/      prompt.txt, task_manager.py
stage3-cli/      prompt.txt, test_task_manager.py, validation_report.md
docs/            WORKFLOW.md (diagram + step-by-step notes)
run_workflow.py  chains all three stages, one pass/fail result
```

## Examples

### Creating a task

```python
from stage2_ide.task_manager import add_task

task = add_task("Write report", priority="high", due_date="2026-12-01")
# {
#   'id': 1, 'title': 'Write report', 'priority': 'high',
#   'due_date': '2026-12-01', 'created_at': '...', 'completed': False
# }
```

### Validation errors

```python
add_task("", "high", "2026-12-01")        # ValueError: title must be a non-empty string
add_task("Buy milk", "urgent", "2026-12-01") # ValueError: priority must be one of ('low', 'medium', 'high')
add_task("Buy milk", "low", "2020-01-01")   # ValueError: due_date must not be earlier than today
add_task("Buy milk", "low", "2026/12/01")   # ValueError: due_date must be an ISO 8601 date (YYYY-MM-DD)
```

### Checking if a task is overdue

```python
from stage2_ide.task_manager import is_overdue

past_task = {"title": "Old task", "priority": "low", "due_date": "2020-01-01", "completed": False}
is_overdue(past_task)   # True

done_task = {**past_task, "completed": True}
is_overdue(done_task)   # False — completed tasks are never overdue
```

### Filtering and sorting tasks by priority

```python
from stage2_ide.task_manager import list_by_priority

tasks = [
    {"title": "A", "priority": "high", "due_date": "2026-11-10", "completed": False},
    {"title": "B", "priority": "low",  "due_date": "2026-09-01", "completed": False},
    {"title": "C", "priority": "high", "due_date": "2026-08-15", "completed": False},
]

list_by_priority(tasks, "high")
# [{'title': 'C', 'due_date': '2026-08-15', ...}, {'title': 'A', 'due_date': '2026-11-10', ...}]
# Results are sorted by due_date ascending.
```

### Running the full workflow

```
python run_workflow.py
```

Expected output:

```
[1/3] Spec check ...  PASS
[2/3] Implementation check ...  PASS
[3/3] Running tests (pytest) ...  13 passed in 0.11s
RESULT: PASS
```

## How this meets the evaluation criteria

- **Functionality** — `run_workflow.py` runs end-to-end; all 13 tests
  pass (see `stage3-cli/validation_report.md`).
- **Adaptability** — every stage only depends on a plain artifact
  (JSON, `.py`, test output), never on a specific vendor; any chat, IDE,
  or CLI AI tool can produce it.
- **Documentation** — [docs/WORKFLOW.md](docs/WORKFLOW.md) has a
  diagram and step-by-step notes; every stage folder has its exact
  prompt.
- **Efficiency** — one command (`run_workflow.py`) replaces manually
  re-checking the spec, the implementation, and the tests by hand.
