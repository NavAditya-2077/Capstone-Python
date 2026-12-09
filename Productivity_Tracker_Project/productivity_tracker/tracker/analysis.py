"""Pandas-based productivity analysis, insights and charts."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from .validation import TrackerError

COLORS = {"blue": "#2f6fdd", "green": "#2a9d6f", "amber": "#e0a030",
          "red": "#d9534f", "grey": "#8a94a6"}


class AnalysisError(TrackerError):
    """Raised when there is not enough data to analyse."""


def to_dataframe(tasks):
    if not tasks:
        raise AnalysisError("No tasks available to analyse. Add some tasks first.")
    df = pd.DataFrame(tasks)
    for col in ("due_date", "created_at", "completed_at"):
        df[col] = pd.to_datetime(df[col], errors="coerce")
    df["done"] = df["status"] == "Completed"
    df["days_to_complete"] = (df["completed_at"] - df["created_at"]).dt.days
    df["on_time"] = df["done"] & (df["completed_at"] <= df["due_date"])
    return df


def compute_metrics(df):
    """Return headline productivity metrics as a dict."""
    total = len(df)
    done = df[df["done"]]
    pending = df[~df["done"]]
    today = pd.Timestamp.today().normalize()
    overdue = pending[pending["due_date"] < today]

    both = done.dropna(subset=["actual_minutes"])
    accuracy = None
    if not both.empty:
        accuracy = float(both["actual_minutes"].sum() / both["estimated_minutes"].sum())

    cat_rate = df.groupby("category")["done"].mean().sort_values(ascending=False)
    weekly = (done.set_index("completed_at").resample("W")["id"].count()
              if not done.empty else pd.Series(dtype=int))

    return {
        "total_tasks": total,
        "completed": int(len(done)),
        "pending": int(len(pending)),
        "overdue": int(len(overdue)),
        "completion_rate": round(len(done) / total * 100, 1),
        "on_time_rate": round(done["on_time"].mean() * 100, 1) if len(done) else 0.0,
        "avg_days_to_complete": (round(float(done["days_to_complete"].mean()), 1)
                                 if len(done) else None),
        "estimate_ratio": round(accuracy, 2) if accuracy is not None else None,
        "best_category": cat_rate.index[0] if len(cat_rate) else None,
        "weakest_category": cat_rate.index[-1] if len(cat_rate) else None,
        "category_rates": {k: round(float(x) * 100, 1) for k, x in cat_rate.items()},
        "priority_rates": {k: round(float(x) * 100, 1) for k, x in
                           df.groupby("priority")["done"].mean().items()},
        "weekly_completions": {str(k.date()): int(x) for k, x in weekly.items()},
    }


def generate_insights(m):
    """Turn metrics into plain-English insights."""
    out = [f"You completed {m['completed']} of {m['total_tasks']} tasks "
           f"({m['completion_rate']}% completion rate)."]
    if m["completed"]:
        out.append(f"{m['on_time_rate']}% of completed tasks were finished on or "
                   f"before their due date.")
        if m["avg_days_to_complete"] is not None:
            out.append(f"Tasks take {m['avg_days_to_complete']} days on average "
                       f"from creation to completion.")
    if m["best_category"] and m["weakest_category"] != m["best_category"]:
        out.append(f"Strongest category: {m['best_category']} "
                   f"({m['category_rates'][m['best_category']]}% done). "
                   f"Needs attention: {m['weakest_category']} "
                   f"({m['category_rates'][m['weakest_category']]}% done).")
    if m["overdue"]:
        out.append(f"{m['overdue']} pending task(s) are overdue - clear these first.")
    if m["estimate_ratio"] is not None:
        r = m["estimate_ratio"]
        if r > 1.15:
            out.append(f"Tasks take {r:.2f}x longer than estimated - add a time buffer.")
        elif r < 0.85:
            out.append(f"Tasks finish faster than estimated ({r:.2f}x) - "
                       f"you can plan more per day.")
        else:
            out.append(f"Time estimates are accurate (actual/estimate = {r:.2f}).")
    weekly = m["weekly_completions"]
    if len(weekly) >= 2:
        vals = list(weekly.values())
        trend = "rising" if vals[-1] > vals[0] else "falling" if vals[-1] < vals[0] else "flat"
        out.append(f"Weekly completions are {trend} ({vals[0]} -> {vals[-1]}).")
    return out


def _style(ax, title, xlabel="", ylabel=""):
    ax.set_title(title, fontsize=12, fontweight="bold", loc="left")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.25)


def make_charts(df, out_dir="charts"):
    """Create 4 labelled charts and return their file paths."""
    os.makedirs(out_dir, exist_ok=True)
    paths = []

    # 1. Completion rate by category
    rates = (df.groupby("category")["done"].mean() * 100).sort_values()
    fig, ax = plt.subplots(figsize=(7, 4))
    bars = ax.barh(rates.index, rates.values, color=COLORS["blue"])
    ax.bar_label(bars, fmt="%.0f%%", padding=3)
    ax.set_xlim(0, 110)
    _style(ax, "Completion rate by category", "% of tasks completed")
    ax.grid(axis="x", alpha=0.25)
    ax.grid(axis="y", visible=False)
    p = os.path.join(out_dir, "completion_by_category.png")
    fig.tight_layout(); fig.savefig(p, dpi=150); plt.close(fig); paths.append(p)

    # 2. Weekly completion trend
    done = df[df["done"]]
    fig, ax = plt.subplots(figsize=(7, 4))
    if not done.empty:
        weekly = done.set_index("completed_at").resample("W")["id"].count()
        ax.plot(weekly.index, weekly.values, marker="o", color=COLORS["green"], lw=2)
        ax.fill_between(weekly.index, weekly.values, alpha=0.12, color=COLORS["green"])
        for x, y in zip(weekly.index, weekly.values):
            ax.annotate(str(y), (x, y), textcoords="offset points",
                        xytext=(0, 7), ha="center", fontsize=8)
        fig.autofmt_xdate()
    _style(ax, "Tasks completed per week", "Week ending", "Tasks completed")
    p = os.path.join(out_dir, "weekly_trend.png")
    fig.tight_layout(); fig.savefig(p, dpi=150); plt.close(fig); paths.append(p)

    # 3. Status by priority (stacked)
    ct = pd.crosstab(df["priority"], df["status"])
    ct = ct.reindex(index=[x for x in ("High", "Medium", "Low") if x in ct.index])
    colors = {"Completed": COLORS["green"], "In Progress": COLORS["amber"],
              "Pending": COLORS["grey"]}
    fig, ax = plt.subplots(figsize=(7, 4))
    bottom = pd.Series(0, index=ct.index)
    for status in ("Completed", "In Progress", "Pending"):
        if status in ct.columns:
            ax.bar(ct.index, ct[status], bottom=bottom, label=status, color=colors[status])
            bottom += ct[status]
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3)
    _style(ax, "Task status by priority", "Priority", "Number of tasks")
    p = os.path.join(out_dir, "status_by_priority.png")
    fig.tight_layout(); fig.savefig(p, dpi=150); plt.close(fig); paths.append(p)

    # 4. Estimated vs actual minutes by category
    both = df.dropna(subset=["actual_minutes"])
    fig, ax = plt.subplots(figsize=(7, 4))
    if not both.empty:
        g = both.groupby("category")[["estimated_minutes", "actual_minutes"]].mean()
        x = range(len(g))
        w = 0.38
        ax.bar([i - w / 2 for i in x], g["estimated_minutes"], w,
               label="Estimated", color=COLORS["grey"])
        ax.bar([i + w / 2 for i in x], g["actual_minutes"], w,
               label="Actual", color=COLORS["blue"])
        ax.set_xticks(list(x)); ax.set_xticklabels(g.index)
        ax.legend(frameon=False)
    _style(ax, "Estimated vs actual time (avg per task)", "Category", "Minutes")
    p = os.path.join(out_dir, "estimate_vs_actual.png")
    fig.tight_layout(); fig.savefig(p, dpi=150); plt.close(fig); paths.append(p)

    return paths


def run_analysis(tasks, out_dir="charts"):
    df = to_dataframe(tasks)
    metrics = compute_metrics(df)
    return metrics, generate_insights(metrics), make_charts(df, out_dir)
