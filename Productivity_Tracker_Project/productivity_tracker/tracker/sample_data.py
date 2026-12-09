"""Deterministic sample-data generator (about 6 weeks of task history)."""
import random
from datetime import date, timedelta

TITLES = {
    "Study": ["Revise probability notes", "Python lab practice", "Solve linear algebra set",
              "Read physics chapter", "Web dev HTML exercise", "Prepare viva answers",
              "Make flashcards", "Mock test"],
    "Work": ["Update project README", "Fix CSS bug", "Plan sprint tasks",
             "Review pull request", "Write meeting notes", "Prepare Figma wireframe"],
    "Personal": ["Pay phone bill", "Clean desk", "Call family", "Plan weekend trip",
                 "Buy stationery"],
    "Health": ["Morning run", "Gym session", "Stretching routine", "Meal prep"],
    "Other": ["Organise files", "Backup laptop", "Renew library card"],
}
COMPLETION_CHANCE = {"Study": 0.85, "Work": 0.75, "Personal": 0.6, "Health": 0.5, "Other": 0.4}


def generate(n=40, seed=7, today=None):
    rng = random.Random(seed)
    today = today or date.today()
    tasks = []
    for i in range(1, n + 1):
        category = rng.choices(list(TITLES), weights=[10, 6, 5, 5, 3])[0]
        created = today - timedelta(days=rng.randint(1, 42))
        due = created + timedelta(days=rng.randint(1, 10))
        estimate = rng.choice([15, 20, 30, 45, 60, 90, 120])
        task = {
            "id": i,
            "title": rng.choice(TITLES[category]),
            "description": "",
            "category": category,
            "priority": rng.choices(["High", "Medium", "Low"], weights=[3, 4, 3])[0],
            "status": "Pending",
            "due_date": due.isoformat(),
            "created_at": created.isoformat(),
            "completed_at": None,
            "estimated_minutes": estimate,
            "actual_minutes": None,
        }
        if rng.random() < COMPLETION_CHANCE[category]:
            finished = created + timedelta(days=rng.randint(0, 12))
            if finished > today:
                finished = today
            task.update(
                status="Completed",
                completed_at=finished.isoformat(),
                actual_minutes=max(5, int(estimate * rng.uniform(0.7, 1.6))),
            )
        elif rng.random() < 0.25:
            task["status"] = "In Progress"
        tasks.append(task)
    return tasks


# ---------------------------------------------------------------------------
# Hand-written sample history modelled on a first-semester exam-season routine:
# a light first week, then a busy stretch of revision just before end-terms.
# Columns: title, category, priority, created, due, completed, est_min, actual_min, status
_ROWS = [
    ("Finish Web Dev HTML lab", "Study", "Medium", "11-25", "11-28", "11-29", 60, 75),
    ("Prepare standard deviation presentation", "Study", "High", "11-25", "11-27", "11-27", 120, 140),
    ("Pay mobile recharge", "Personal", "Low", "11-26", "11-27", "11-27", 10, 10),
    ("Python loops practice set", "Study", "Medium", "11-26", "11-30", "12-01", 60, 70),
    ("Clean room and desk", "Personal", "Low", "11-27", "11-29", "12-02", 30, 40),
    ("Watch Figma prototyping tutorial", "Study", "Low", "11-28", "12-03", None, 45, None),
    ("Call home", "Personal", "Low", "11-29", "11-30", "11-30", 20, 25),
    ("Physics numericals chapter 1", "Study", "Medium", "11-30", "12-03", "12-04", 60, 80),
    ("Laundry", "Personal", "Low", "12-01", "12-02", "12-02", 40, 45),
    ("Linear algebra practice set", "Study", "Medium", "12-01", "12-04", "12-05", 90, 100),
    ("Web Dev viva prep HTML and CSS", "Study", "High", "12-02", "12-05", "12-05", 120, 130),
    ("Buy stationery for exams", "Personal", "Low", "12-03", "12-05", "12-05", 30, 25),
    ("Grocery shopping", "Personal", "Low", "12-04", "12-07", None, 45, None),
    ("Python revision units 1 and 2", "Study", "High", "12-05", "12-08", "12-08", 90, 95),
    ("Python revision units 3 and 4", "Study", "High", "12-05", "12-09", "12-09", 90, 100),
    ("Python lab programs revision", "Study", "High", "12-06", "12-10", "IP", 90, None),
    ("Build Python capstone project", "Study", "High", "12-06", "12-09", "12-09", 240, 270),
    ("Probability problem practice", "Study", "High", "12-06", "12-12", None, 90, None),
    ("Web Dev JavaScript practice", "Study", "Medium", "12-07", "12-13", None, 60, None),
    ("Physics formula sheet", "Study", "Medium", "12-07", "12-10", "12-09", 50, 45),
    ("CS Fundamentals notes revision", "Study", "Medium", "12-07", "12-11", "IP", 60, None),
    ("Design Thinking prototype review", "Study", "Low", "12-08", "12-14", None, 45, None),
    ("Book train ticket home", "Personal", "Medium", "12-08", "12-09", "12-09", 15, 20),
    ("Backup laptop files", "Personal", "Low", "12-08", "12-09", "12-09", 20, 15),
    ("Write capstone report", "Study", "High", "12-08", "12-09", "12-09", 120, 150),
]


def realistic(year=2026):
    """Return the hand-written exam-season sample history (25 tasks)."""
    tasks = []
    for i, (title, cat, pri, created, due, done, est, actual) in enumerate(_ROWS, 1):
        status = "Pending"
        completed = None
        if done == "IP":
            status = "In Progress"
        elif done:
            status, completed = "Completed", f"{year}-{done}"
        tasks.append({
            "id": i, "title": title, "description": "", "category": cat,
            "priority": pri, "status": status, "due_date": f"{year}-{due}",
            "created_at": f"{year}-{created}", "completed_at": completed,
            "estimated_minutes": est, "actual_minutes": actual,
        })
    return tasks
