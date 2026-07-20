"""Task Manager module — implements the spec in stage1-chat/output-spec.json."""

from datetime import datetime, timezone, date
from itertools import count

_ALLOWED_PRIORITIES = ("low", "medium", "high")
_MAX_TITLE_LENGTH = 100
_id_counter = count(1)


def _parse_iso_date(value: str) -> date:
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        raise ValueError(f"due_date must be an ISO 8601 date (YYYY-MM-DD), got: {value!r}")


def add_task(title: str, priority: str, due_date: str) -> dict:
    if not isinstance(title, str) or not title.strip():
        raise ValueError("title must be a non-empty string")
    if len(title) > _MAX_TITLE_LENGTH:
        raise ValueError(f"title must be at most {_MAX_TITLE_LENGTH} characters")
    if priority not in _ALLOWED_PRIORITIES:
        raise ValueError(f"priority must be one of {_ALLOWED_PRIORITIES}, got: {priority!r}")

    parsed_due_date = _parse_iso_date(due_date)
    if parsed_due_date < date.today():
        raise ValueError("due_date must not be earlier than today")

    return {
        "id": next(_id_counter),
        "title": title,
        "priority": priority,
        "due_date": due_date,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "completed": False,
    }


def is_overdue(task: dict) -> bool:
    if task.get("completed"):
        return False
    return _parse_iso_date(task["due_date"]) < date.today()


def list_by_priority(tasks: list, priority: str) -> list:
    if priority not in _ALLOWED_PRIORITIES:
        raise ValueError(f"priority must be one of {_ALLOWED_PRIORITIES}, got: {priority!r}")

    matching = [task for task in tasks if task["priority"] == priority]
    return sorted(matching, key=lambda task: task["due_date"])
