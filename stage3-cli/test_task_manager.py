"""Tests generated from stage1-chat/output-spec.json edge_cases, validating
stage2-ide/task_manager.py."""

import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "stage2-ide"))
from task_manager import add_task, is_overdue, list_by_priority  # noqa: E402

TODAY = date.today().isoformat()
YESTERDAY = (date.today() - timedelta(days=1)).isoformat()
TOMORROW = (date.today() + timedelta(days=1)).isoformat()


def test_add_task_valid():
    task = add_task("Write report", "high", TOMORROW)
    assert task["title"] == "Write report"
    assert task["priority"] == "high"
    assert task["due_date"] == TOMORROW
    assert task["completed"] is False
    assert "id" in task and "created_at" in task


def test_add_task_empty_title_raises():
    with pytest.raises(ValueError):
        add_task("", "low", TOMORROW)


def test_add_task_title_too_long_raises():
    with pytest.raises(ValueError):
        add_task("x" * 101, "low", TOMORROW)


def test_add_task_invalid_priority_raises():
    with pytest.raises(ValueError):
        add_task("Task", "urgent", TOMORROW)


def test_add_task_due_date_in_past_raises():
    with pytest.raises(ValueError):
        add_task("Task", "low", YESTERDAY)


def test_add_task_due_date_today_allowed():
    task = add_task("Task due today", "medium", TODAY)
    assert task["due_date"] == TODAY


def test_add_task_malformed_due_date_raises():
    with pytest.raises(ValueError):
        add_task("Task", "low", "2026/07/20")


def test_is_overdue_true_for_past_incomplete_task():
    task = add_task("Task", "low", TOMORROW)
    task["due_date"] = YESTERDAY
    assert is_overdue(task) is True


def test_is_overdue_false_for_completed_task():
    task = add_task("Task", "low", TOMORROW)
    task["due_date"] = YESTERDAY
    task["completed"] = True
    assert is_overdue(task) is False


def test_is_overdue_false_for_due_today():
    task = add_task("Task", "low", TODAY)
    assert is_overdue(task) is False


def test_list_by_priority_empty_when_no_match():
    tasks = [add_task("A", "low", TOMORROW)]
    assert list_by_priority(tasks, "high") == []


def test_list_by_priority_sorted_by_due_date():
    far = (date.today() + timedelta(days=5)).isoformat()
    near = (date.today() + timedelta(days=1)).isoformat()
    t1 = add_task("Far", "medium", far)
    t2 = add_task("Near", "medium", near)
    result = list_by_priority([t1, t2], "medium")
    assert [t["title"] for t in result] == ["Near", "Far"]


def test_list_by_priority_invalid_priority_raises():
    with pytest.raises(ValueError):
        list_by_priority([], "urgent")
