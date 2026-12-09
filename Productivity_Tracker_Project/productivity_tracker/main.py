#!/usr/bin/env python3
"""Productivity Tracker - command line entry point.

Run `python main.py` for the interactive menu, or use sub-commands:
  python main.py add "Title" Study High 2026-12-20 --minutes 45
  python main.py list | search KEYWORD | done ID | delete ID | analyze | demo
"""
import argparse
import sys

from tracker import storage
from tracker.analysis import AnalysisError, run_analysis
from tracker.manager import TaskManager, format_table
from tracker.sample_data import realistic
from tracker.validation import CATEGORIES, PRIORITIES, TrackerError


# ---------------------------------------------------------------- commands
def cmd_add(mgr, a):
    t = mgr.add(a.title, a.category, a.priority, a.due, a.description, a.minutes)
    print(f"Added task #{t['id']}: {t['title']}")


def cmd_list(mgr, a):
    print(format_table(mgr.list_tasks(a.status, a.category, a.priority, a.sort)))


def cmd_search(mgr, a):
    print(format_table(mgr.search(a.keyword)))


def cmd_update(mgr, a):
    changes = {k: getattr(a, k) for k in
               ("title", "category", "priority", "status", "description")
               if getattr(a, k) is not None}
    if a.due is not None:
        changes["due_date"] = a.due
    if a.minutes is not None:
        changes["estimated_minutes"] = a.minutes
    t = mgr.update(a.id, **changes)
    print(f"Updated task #{t['id']}: {t['title']} [{t['status']}]")


def cmd_done(mgr, a):
    t = mgr.complete(a.id, a.actual)
    print(f"Completed task #{t['id']}: {t['title']}")


def cmd_delete(mgr, a):
    t = mgr.delete(a.id)
    print(f"Deleted task #{t['id']}: {t['title']}")


def cmd_analyze(mgr, a):
    metrics, insights, charts = run_analysis(mgr.tasks, a.charts)
    print("=== PRODUCTIVITY SUMMARY ===")
    for key in ("total_tasks", "completed", "pending", "overdue", "completion_rate",
                "on_time_rate", "avg_days_to_complete", "estimate_ratio"):
        print(f"  {key.replace('_', ' ').title():<26}{metrics[key]}")
    print("\n=== COMPLETION RATE BY CATEGORY (%) ===")
    for k, val in metrics["category_rates"].items():
        print(f"  {k:<12}{val}")
    print("\n=== INSIGHTS ===")
    for line in insights:
        print(f"  - {line}")
    print("\nCharts saved:")
    for p in charts:
        print(f"  {p}")


def cmd_export(mgr, a):
    storage.export_csv(mgr.tasks, a.file)
    print(f"Exported {len(mgr.tasks)} tasks to {a.file}")


def cmd_demo(mgr, a):
    storage.save_tasks(realistic(), mgr.path)
    mgr.tasks = storage.load_tasks(mgr.path)
    print(f"Loaded {len(mgr.tasks)} sample tasks (exam-season history) into {mgr.path}")


# ---------------------------------------------------------- interactive menu
MENU = """
==== PRODUCTIVITY TRACKER ====
1. Add task          5. Search tasks
2. List tasks        6. Analyze productivity
3. Update task       7. Load sample data
4. Complete task     8. Delete task
                     0. Exit
"""


def ask(prompt, options=None):
    hint = f" ({'/'.join(options)})" if options else ""
    return input(f"{prompt}{hint}: ").strip()


def interactive(mgr):
    while True:
        print(MENU)
        choice = ask("Choose an option")
        try:
            if choice == "1":
                t = mgr.add(ask("Title"), ask("Category", CATEGORIES),
                            ask("Priority", PRIORITIES), ask("Due date YYYY-MM-DD"),
                            ask("Description (optional)"), ask("Estimated minutes") or 30)
                print(f"Added task #{t['id']}.")
            elif choice == "2":
                print(format_table(mgr.list_tasks()))
            elif choice == "3":
                tid = ask("Task id")
                field = ask("Field", ["title", "category", "priority", "status", "due_date"])
                mgr.update(tid, **{field: ask("New value")})
                print("Task updated.")
            elif choice == "4":
                t = mgr.complete(ask("Task id"), ask("Actual minutes (optional)") or None)
                print(f"Completed #{t['id']}.")
            elif choice == "5":
                print(format_table(mgr.search(ask("Keyword"))))
            elif choice == "6":
                cmd_analyze(mgr, argparse.Namespace(charts="charts"))
            elif choice == "7":
                cmd_demo(mgr, None)
            elif choice == "8":
                print(f"Deleted #{mgr.delete(ask('Task id'))['id']}.")
            elif choice == "0":
                print("Goodbye!")
                return
            else:
                print("Invalid option. Enter a number from the menu.")
        except (TrackerError, AnalysisError) as exc:
            print(f"Error: {exc}")
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            return


# ------------------------------------------------------------------ parser
def build_parser():
    p = argparse.ArgumentParser(description="Task and productivity tracker")
    p.add_argument("--data", default=storage.DEFAULT_PATH, help="JSON data file")
    sub = p.add_subparsers(dest="command")

    s = sub.add_parser("add"); s.set_defaults(func=cmd_add)
    s.add_argument("title"); s.add_argument("category"); s.add_argument("priority")
    s.add_argument("due", help="YYYY-MM-DD")
    s.add_argument("--description", default=""); s.add_argument("--minutes", default=30)

    s = sub.add_parser("list"); s.set_defaults(func=cmd_list)
    s.add_argument("--status"); s.add_argument("--category"); s.add_argument("--priority")
    s.add_argument("--sort", choices=["score", "due", "id"], default="score")

    s = sub.add_parser("search"); s.set_defaults(func=cmd_search)
    s.add_argument("keyword")

    s = sub.add_parser("update"); s.set_defaults(func=cmd_update)
    s.add_argument("id")
    for f in ("title", "category", "priority", "status", "description", "due", "minutes"):
        s.add_argument(f"--{f}")

    s = sub.add_parser("done"); s.set_defaults(func=cmd_done)
    s.add_argument("id"); s.add_argument("--actual")

    s = sub.add_parser("delete"); s.set_defaults(func=cmd_delete)
    s.add_argument("id")

    s = sub.add_parser("analyze"); s.set_defaults(func=cmd_analyze)
    s.add_argument("--charts", default="charts")

    s = sub.add_parser("export"); s.set_defaults(func=cmd_export)
    s.add_argument("file")

    s = sub.add_parser("demo"); s.set_defaults(func=cmd_demo)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        mgr = TaskManager(args.data)
        if args.command is None:
            interactive(mgr)
        else:
            args.func(mgr, args)
        return 0
    except (TrackerError, AnalysisError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
