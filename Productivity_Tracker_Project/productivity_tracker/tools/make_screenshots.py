"""Render text traces in outputs/ as terminal-style PNG screenshots."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs")

def shot(txt_name, png_name, title, max_lines=None):
    lines = open(os.path.join(OUT, txt_name), encoding="utf-8").read().rstrip().split("\n")
    if max_lines:
        lines = lines[:max_lines]
    h = 0.5 + 0.2 * len(lines)
    fig = plt.figure(figsize=(10, h), facecolor="#1e1e2e")
    fig.text(0.015, 1 - 0.28 / h, "● ● ●  " + title, color="#9aa4b8", fontsize=8,
             family="monospace", va="center")
    for i, line in enumerate(lines):
        color = "#e06c75" if line.startswith("Error") else \
                "#7fd1a5" if line.startswith("$") else "#d8dee9"
        fig.text(0.015, 1 - (0.55 + 0.2 * i) / h, line, color=color, fontsize=8,
                 family="monospace", va="center")
    fig.savefig(os.path.join(OUT, png_name), dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)

shot("run_trace.txt", "screenshot_run.png", "productivity_tracker - sample run")
shot("error_handling_trace.txt", "screenshot_errors.png", "productivity_tracker - error handling")
shot("pytest_results.txt", "screenshot_tests.png", "pytest -v")
print("done")
