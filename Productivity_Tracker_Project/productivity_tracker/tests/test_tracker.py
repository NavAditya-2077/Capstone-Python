"""Tests: valid, invalid and boundary inputs + error handling."""
import json
from datetime import date, timedelta

import pytest

from main import main
from tracker import storage
from tracker.analysis import AnalysisError, compute_metrics, run_analysis, to_dataframe
from tracker.manager import TaskManager, priority_score
from tracker.sample_data import generate
from tracker.validation import (StorageError, TaskNotFoundError, ValidationError,
                                validate_date, validate_minutes, validate_title)

FUTURE = (date.today() + timedelta(days=5)).isoformat()


@pytest.fixture
def mgr(tmp_path):
    return TaskManager(str(tmp_path / "tasks.json"))


# ---------------- valid input ----------------
def test_add_valid_task(mgr):
    t = mgr.add("Write report", "study", "high", FUTURE, "intro", 45)
    assert t["id"] == 1 and t["category"] == "Study" and t["priority"] == "High"
    assert t["status"] == "Pending" and t["estimated_minutes"] == 45


def test_persistence_between_sessions(tmp_path):
    path = str(tmp_path / "t.json")
    TaskManager(path).add("Persist me", "Work", "Low", FUTURE)
    assert TaskManager(path).tasks[0]["title"] == "Persist me"


def test_update_and_complete(mgr):
    t = mgr.add("Task", "Work", "Low", FUTURE)
    mgr.update(t["id"], priority="High", title="Renamed")
    assert mgr.get(1)["priority"] == "High" and mgr.get(1)["title"] == "Renamed"
    mgr.complete(1, 20)
    assert mgr.get(1)["status"] == "Completed"
    assert mgr.get(1)["completed_at"] == date.today().isoformat()
    assert mgr.get(1)["actual_minutes"] == 20


def test_reopen_clears_completion(mgr):
    mgr.add("Task", "Work", "Low", FUTURE)
    mgr.complete(1, 10)
    mgr.update(1, status="Pending")
    assert mgr.get(1)["completed_at"] is None


def test_delete_and_id_not_reused_incorrectly(mgr):
    mgr.add("A", "Work", "Low", FUTURE)
    mgr.add("B", "Work", "Low", FUTURE)
    mgr.delete(1)
    assert [t["id"] for t in mgr.tasks] == [2]
    assert mgr.add("C", "Work", "Low", FUTURE)["id"] == 3


def test_search_case_insensitive(mgr):
    mgr.add("Revise Python notes", "Study", "High", FUTURE)
    mgr.add("Buy milk", "Personal", "Low", FUTURE)
    assert len(mgr.search("python")) == 1
    assert mgr.search("zzz") == []


def test_priority_sorting(mgr):
    mgr.add("low", "Work", "Low", FUTURE)
    mgr.add("high", "Work", "High", FUTURE)
    assert mgr.list_tasks()[0]["title"] == "high"


def test_priority_score_rules():
    base = {"status": "Pending", "priority": "High"}
    today = date(2026, 12, 1)
    assert priority_score({**base, "due_date": "2026-11-30"}, today) == 45  # overdue
    assert priority_score({**base, "due_date": "2026-12-01"}, today) == 42  # today
    assert priority_score({**base, "due_date": "2026-12-20"}, today) == 30  # far
    assert priority_score({**base, "status": "Completed",
                           "due_date": "2026-12-01"}, today) == 0


# ---------------- invalid input ----------------
@pytest.mark.parametrize("title", ["", "   ", None, 123])
def test_invalid_title(mgr, title):
    with pytest.raises(ValidationError):
        mgr.add(title, "Work", "Low", FUTURE)


@pytest.mark.parametrize("cat,pri", [("Gaming", "Low"), ("Work", "Urgent"), ("", "Low")])
def test_invalid_category_priority(mgr, cat, pri):
    with pytest.raises(ValidationError):
        mgr.add("x", cat, pri, FUTURE)


@pytest.mark.parametrize("bad", ["2026-13-45", "12/20/2026", "tomorrow", "", None])
def test_invalid_dates(bad):
    with pytest.raises(ValidationError):
        validate_date(bad)


@pytest.mark.parametrize("bad", ["abc", "", "-5", "0", 1.5e9, True, None])
def test_invalid_minutes(bad):
    with pytest.raises(ValidationError):
        validate_minutes(bad)


def test_unknown_task_id(mgr):
    with pytest.raises(TaskNotFoundError):
        mgr.get(99)
    with pytest.raises(ValidationError):
        mgr.get("abc")
    with pytest.raises(TaskNotFoundError):
        mgr.delete(5)


def test_update_rejects_bad_field_and_empty(mgr):
    mgr.add("x", "Work", "Low", FUTURE)
    with pytest.raises(ValidationError):
        mgr.update(1, colour="red")
    with pytest.raises(ValidationError):
        mgr.update(1)
    with pytest.raises(ValidationError):
        mgr.update(1, status="Done-ish")


def test_empty_search_keyword(mgr):
    with pytest.raises(ValidationError):
        mgr.search("  ")


# ---------------- boundary input ----------------
def test_title_length_boundary():
    assert validate_title("a" * 80) == "a" * 80
    with pytest.raises(ValidationError):
        validate_title("a" * 81)


def test_minutes_boundaries():
    assert validate_minutes(1) == 1
    assert validate_minutes(1440) == 1440
    assert validate_minutes("60") == 60
    with pytest.raises(ValidationError):
        validate_minutes(1441)


def test_leap_day_dates():
    assert validate_date("2028-02-29") == "2028-02-29"
    with pytest.raises(ValidationError):
        validate_date("2027-02-29")


def test_past_date_rule():
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    assert validate_date(yesterday) == yesterday
    with pytest.raises(ValidationError):
        validate_date(yesterday, allow_past=False)
    assert validate_date(date.today().isoformat(), allow_past=False)


def test_whitespace_title_normalised():
    assert validate_title("  hello    world ") == "hello world"


# ---------------- storage errors ----------------
def test_corrupted_json(tmp_path):
    p = tmp_path / "bad.json"
    p.write_text("{not valid json")
    with pytest.raises(StorageError, match="corrupted"):
        TaskManager(str(p))


def test_non_list_json(tmp_path):
    p = tmp_path / "obj.json"
    p.write_text('{"a": 1}')
    with pytest.raises(StorageError):
        TaskManager(str(p))


def test_empty_and_missing_file(tmp_path):
    (tmp_path / "e.json").write_text("")
    assert TaskManager(str(tmp_path / "e.json")).tasks == []
    assert TaskManager(str(tmp_path / "missing.json")).tasks == []


def test_csv_export(mgr, tmp_path):
    mgr.add("x", "Work", "Low", FUTURE)
    out = tmp_path / "o.csv"
    storage.export_csv(mgr.tasks, str(out))
    assert out.read_text().splitlines()[0].startswith("id,title")


# ---------------- analysis ----------------
def test_analysis_metrics():
    df = to_dataframe(generate(40, seed=1))
    m = compute_metrics(df)
    assert m["total_tasks"] == 40
    assert m["completed"] + m["pending"] == 40
    assert 0 <= m["completion_rate"] <= 100


def test_analysis_no_data():
    with pytest.raises(AnalysisError):
        run_analysis([])


def test_analysis_creates_charts(tmp_path):
    _, insights, charts = run_analysis(generate(30), str(tmp_path))
    assert len(charts) == 4 and all((tmp_path / p.split("/")[-1]).exists() for p in charts)
    assert insights


def test_analysis_with_nothing_completed(tmp_path):
    tasks = generate(10)
    for t in tasks:
        t.update(status="Pending", completed_at=None, actual_minutes=None)
    metrics, insights, _ = run_analysis(tasks, str(tmp_path))
    assert metrics["completed"] == 0 and insights


# ---------------- CLI error handling ----------------
def test_cli_error_exit_codes(tmp_path, capsys):
    data = str(tmp_path / "c.json")
    assert main(["--data", data, "add", "T", "Work", "High", FUTURE]) == 0
    assert main(["--data", data, "add", "", "Work", "High", FUTURE]) == 1
    assert "Title cannot be empty" in capsys.readouterr().err
    assert main(["--data", data, "done", "99"]) == 1
    empty = str(tmp_path / "empty.json")
    assert main(["--data", empty, "analyze"]) == 1
    assert "No tasks available" in capsys.readouterr().err
    assert main(["--data", data, "analyze", "--charts", str(tmp_path / "ch")]) == 0
