"""JSON file storage with safe (atomic) writes and corruption handling."""
import json
import os
import tempfile

from .validation import StorageError

DEFAULT_PATH = os.path.join("data", "tasks.json")


def load_tasks(path=DEFAULT_PATH):
    """Load a list of task dicts. A missing file means an empty list."""
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as fh:
            content = fh.read().strip()
            if not content:
                return []
            data = json.loads(content)
    except json.JSONDecodeError as exc:
        raise StorageError(
            f"Data file '{path}' is corrupted (line {exc.lineno}). "
            "Fix or delete it and try again."
        ) from exc
    except OSError as exc:
        raise StorageError(f"Cannot read '{path}': {exc.strerror}") from exc
    if not isinstance(data, list):
        raise StorageError(f"Data file '{path}' must contain a JSON list.")
    return data


def save_tasks(tasks, path=DEFAULT_PATH):
    """Write tasks atomically so a crash cannot leave a half-written file."""
    folder = os.path.dirname(os.path.abspath(path))
    try:
        os.makedirs(folder, exist_ok=True)
        fd, tmp_path = tempfile.mkstemp(dir=folder, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(tasks, fh, indent=2, ensure_ascii=False)
        os.replace(tmp_path, path)
    except OSError as exc:
        raise StorageError(f"Cannot write '{path}': {exc.strerror}") from exc


def export_csv(tasks, path):
    """Export tasks to CSV (second supported storage format)."""
    import csv

    fields = [
        "id", "title", "description", "category", "priority", "status",
        "due_date", "created_at", "completed_at",
        "estimated_minutes", "actual_minutes",
    ]
    try:
        with open(path, "w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(tasks)
    except OSError as exc:
        raise StorageError(f"Cannot write '{path}': {exc.strerror}") from exc
