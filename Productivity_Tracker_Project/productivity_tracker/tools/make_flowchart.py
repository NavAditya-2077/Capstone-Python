"""Draw the task-flow diagram used in the report (outputs/flowchart.png)."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "outputs", "flowchart.png")
fig, ax = plt.subplots(figsize=(10, 5.2))
ax.set_xlim(0, 100); ax.set_ylim(0, 52); ax.axis("off")

def box(x, y, w, h, text, fc="#e8eefb", ec="#2f6fdd"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4", fc=fc, ec=ec, lw=1.4))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8.5)

def diamond(cx, cy, w, h, text):
    ax.add_patch(Polygon([(cx, cy + h), (cx + w, cy), (cx, cy - h), (cx - w, cy)],
                         fc="#fff4dc", ec="#e0a030", lw=1.4))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=8)

def arrow(x1, y1, x2, y2, label=None):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="->", color="#444", lw=1.3))
    if label:
        ax.text((x1 + x2) / 2 + 1, (y1 + y2) / 2 + 1.2, label, fontsize=7.5, color="#444")

box(2, 40, 16, 8, "Start\nmain.py\n(menu or command)", "#e3f5ec", "#2a9d6f")
box(26, 40, 18, 8, "User chooses action:\nadd / update / done /\ndelete / search / list")
diamond(60, 44, 11, 6, "Input valid?\n(validation.py)")
box(76, 40, 22, 8, "Show 'Error: ...'\n(TrackerError caught)\nreturn to menu", "#fdeaea", "#d9534f")
box(48, 22, 24, 8, "TaskManager (manager.py)\nadd / update / delete /\nsearch / list + priority score")
box(2, 22, 24, 8, "storage.py\nsave to data/tasks.json\n(atomic write)")
box(2, 4, 24, 8, "Load tasks\n(missing / empty file = [],\ncorrupt file = StorageError)")
box(34, 4, 28, 8, "analysis.py (Pandas)\nmetrics: completion, on-time,\nper category, weekly trend")
box(70, 4, 28, 8, "Outputs: printed summary,\nplain-English insights,\n4 charts in charts/", "#e3f5ec", "#2a9d6f")

arrow(18, 44, 26, 44); arrow(44, 44, 49, 44)
arrow(71, 44, 76, 44, "No")
arrow(60, 38, 60, 30.6, "Yes")
arrow(48, 26, 26.6, 26, "save")
arrow(14, 22, 14, 12.6)
arrow(26.6, 8, 34, 8, "analyze")
arrow(62, 8, 70, 8)
plt.tight_layout()
fig.savefig(OUT, dpi=170)
print(OUT)
