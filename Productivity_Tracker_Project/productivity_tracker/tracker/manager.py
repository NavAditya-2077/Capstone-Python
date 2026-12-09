"""Core task operations: add, update, delete, search, list."""
from datetime import date

from . import storage, validation as v

PRIORITY_WEIGHT = {"High": 3, "Medium": 2, "Low": 1}


def priority_score(task, today=None):
    """Priority rule used to sort the to-do list (higher = do sooner).

    score = priority weight * 10, plus urgency from the due date:
      overdue +15, due today +12, due within 3 days +8, within 7 days +4.
    Completed tasks always score 0.
    """
    if task["status"] == "Completed":
        return 0
    today = today or date.today()
    score = PRIORITY_WEIGHT[task["priority"]] * 10
    days_left = (date.fromisoformat(task["due_date"]) - today).days
    if days_left < 0:
        score += 15
    elif days_left == 0:
        score += 12
    elif days_left <= 3:
        score += 8
    elif days_left <= 7:
        score += 4
    return score


class TaskManager:
    def __init__(self, path=storage.DEFAULT_PATH):
        self.path = path
        self.tasks = storage.load_tasks(path)

    # ---- helpers -------------------------------------------------------
    def _save(self):
        storage.save_tasks(self.tasks, self.path)

    def _next_id(self):
        return max((t["id"] for t in self.tasks), default=0) + 1

    def get(self, task_id):
        task_id = v.validate_task_id(task_id)
        for task in self.tasks:
            if task["id"] == task_id:
                return task
        raise v.TaskNotFoundError(f"No task with id {task_id}.")

    # ---- create --------------------------------------------------------
    def add(self, title, category, priority, due_date,
            description="", estimated_minutes=30):
        task = {
            "id": self._next_id(),
            "title": v.validate_title(title),
            "description": str(description or "").strip()[:300],
            "category": v.validate_category(category),
            "priority": v.validate_priority(priority),
            "status": "Pending",
            "due_date": v.validate_date(due_date, "Due date"),
            "created_at": v.today_str(),
            "completed_at": None,
            "estimated_minutes": v.validate_minutes(estimated_minutes),
            "actual_minutes": None,
        }
        self.tasks.append(task)
        self._save()
        return task

    # ---- update --------------------------------------------------------
    def update(self, task_id, **changes):
        task = self.get(task_id)
        allowed = {"title", "description", "category", "priority",
                   "due_date", "status", "estimated_minutes"}
        unknown = set(changes) - allowed
        if unknown:
            raise v.ValidationError(f"Cannot update field(s): {', '.join(sorted(unknown))}.")
        if not changes:
            raise v.ValidationError("Nothing to update.")

        cleaners = {
            "title": v.validate_title,
            "category": v.validate_category,
            "priority": v.validate_priority,
            "status": v.validate_status,
            "due_date": lambda x: v.validate_date(x, "Due date"),
            "estimated_minutes": v.validate_minutes,
            "description": lambda x: str(x or "").strip()[:300],
        }
        cleaned = {k: cleaners[k](val) for k, val in changes.items()}
        task.update(cleaned)
        if cleaned.get("status") == "Completed" and not task["completed_at"]:
            task["completed_at"] = v.today_str()
        elif "status" in cleaned and cleaned["status"] != "Completed":
            task["completed_at"] = None
            task["actual_minutes"] = None
        self._save()
        return task

    def complete(self, task_id, actual_minutes=None):
        task = self.get(task_id)
        minutes = None
        if actual_minutes is not None:
            minutes = v.validate_minutes(actual_minutes, "Actual minutes")
        task["status"] = "Completed"
        task["completed_at"] = task["completed_at"] or v.today_str()
        if minutes is not None:
            task["actual_minutes"] = minutes
        self._save()
        return task

    # ---- delete --------------------------------------------------------
    def delete(self, task_id):
        task = self.get(task_id)
        self.tasks.remove(task)
        self._save()
        return task

    # ---- read ----------------------------------------------------------
    def search(self, keyword):
        if not isinstance(keyword, str) or not keyword.strip():
            raise v.ValidationError("Search keyword cannot be empty.")
        kw = keyword.strip().lower()
        return [t for t in self.tasks
                if kw in t["title"].lower() or kw in t["description"].lower()
                or kw in t["category"].lower()]

    def list_tasks(self, status=None, category=None, priority=None, sort="score"):
        result = list(self.tasks)
        if status:
            status = v.validate_status(status)
            result = [t for t in result if t["status"] == status]
        if category:
            category = v.validate_category(category)
            result = [t for t in result if t["category"] == category]
        if priority:
            priority = v.validate_priority(priority)
            result = [t for t in result if t["priority"] == priority]
        if sort == "due":
            result.sort(key=lambda t: t["due_date"])
        elif sort == "id":
            result.sort(key=lambda t: t["id"])
        else:
            result.sort(key=lambda t: (-priority_score(t), t["due_date"]))
        return result


def format_table(tasks):
    """Return tasks as a printable text table."""
    if not tasks:
        return "No tasks found."
    header = f"{'ID':<4}{'Title':<32}{'Category':<10}{'Priority':<9}{'Status':<12}{'Due':<11}"
    lines = [header, "-" * len(header)]
    for t in tasks:
        title = t["title"] if len(t["title"]) <= 30 else t["title"][:29] + "…"
        lines.append(f"{t['id']:<4}{title:<32}{t['category']:<10}"
                     f"{t['priority']:<9}{t['status']:<12}{t['due_date']:<11}")
    return "\n".join(lines)
