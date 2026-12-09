"""Build Capstone_Report.pdf from the project's real outputs."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (Image, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle, KeepTogether)
from PIL import Image as PILImage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)

from tracker.analysis import to_dataframe, compute_metrics
from tracker import storage
M = compute_metrics(to_dataframe(storage.load_tasks(P("data", "sample_tasks.json"))))
WK = list(M["weekly_completions"].values())
GITHUB_URL = os.environ.get("GITHUB_URL")

ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontSize=16, spaceBefore=10, spaceAfter=6, keepWithNext=1,
                    textColor=colors.HexColor("#1f3a6e"))
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontSize=12, spaceBefore=8, spaceAfter=4, keepWithNext=1)
B = ParagraphStyle("B", parent=ss["BodyText"], fontSize=10, leading=14)
CAP = ParagraphStyle("CAP", parent=B, fontSize=8.5, textColor=colors.grey, alignment=1)
CELL = ParagraphStyle("CELL", parent=B, fontSize=9, leading=12)

def img(path, width=15.5 * cm):
    w, h = PILImage.open(path).size
    return Image(path, width=width, height=width * h / w)

def table(rows, widths, header=True):
    rows = [[Paragraph(str(c), CELL) for c in r] for r in rows]
    t = Table(rows, colWidths=widths, repeatRows=1 if header else 0)
    style = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c5cad3")),
             ("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    if header:
        style.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8eefb")))
    t.setStyle(TableStyle(style))
    return t

def bullets(items):
    return [Paragraph("• " + i, B) for i in items]

S = []
S += [Paragraph("Productivity Tracker", ParagraphStyle("T", parent=H1, fontSize=24, spaceAfter=2)),
      Paragraph("An integrated Python system for task management, productivity analysis and "
                "visual insights", B),
      Paragraph("Capstone Project - B.Tech CSE (Data Science), Semester 1 - Python<br/>"
                "Submitted by: Navaditya" + (f"<br/>GitHub: {GITHUB_URL}" if GITHUB_URL else ""), B), Spacer(1, 8)]

S += [Paragraph("1. Problem and Overview", H1),
      Paragraph("Students and professionals lose track of tasks and rarely see how they actually "
                "spend time. This project is one Python application that (a) manages tasks with "
                "full create / read / update / delete / search support and persistent JSON "
                "storage, (b) analyses the history with Pandas to produce meaningful productivity "
                "metrics, and (c) generates labelled Matplotlib charts and plain-English insights. "
                "It is robust to bad input: every error is caught and reported as a clear "
                "one-line message.", B),
      Paragraph("Technology: Python 3, Pandas, Matplotlib, pytest. Interface: interactive menu "
                "and command-line sub-commands (<font name='Courier'>python main.py</font>).", B)]

S += [Paragraph("2. Phase 1 - Design and Planning", H1),
      Paragraph("Task data fields", H2),
      table([["Field", "Type / rule", "Purpose"],
             ["id", "auto-increment integer", "Unique reference for update/delete"],
             ["title", "text, 1-80 chars, whitespace trimmed", "What needs doing"],
             ["description", "optional text, max 300", "Extra detail, searchable"],
             ["category", "Study, Work, Personal, Health, Other", "Category analysis"],
             ["priority", "High, Medium, Low", "Ordering and priority analysis"],
             ["status", "Pending, In Progress, Completed", "Progress tracking"],
             ["due_date", "YYYY-MM-DD, real calendar date", "Urgency and on-time analysis"],
             ["created_at / completed_at", "ISO dates (set automatically)", "Completion time and trends"],
             ["estimated_minutes / actual_minutes", "integer 1-1440", "Estimate accuracy"]],
            [4.6 * cm, 6 * cm, 5.4 * cm]),
      Paragraph("Priority rule", H2),
      Paragraph("Each open task gets a score used to sort the to-do list: <b>priority weight x 10</b> "
                "(High 30, Medium 20, Low 10) plus an urgency bonus - <b>overdue +15, due today +12, "
                "due within 3 days +8, within 7 days +4</b>. Completed tasks score 0. So a Medium task "
                "that is overdue (35) outranks a High task due next month (30).", B),
      Paragraph("Storage and output format", H2)] \
    + bullets(["<b>Storage:</b> JSON file (<font name='Courier'>data/tasks.json</font>), written "
               "atomically (temp file then replace) so a crash cannot corrupt it; CSV export "
               "is also supported.",
               "<b>Output:</b> aligned text tables for lists/search; a summary block, insights and "
               "four PNG charts for analysis.",
               "<b>Architecture:</b> modules for validation, storage, task logic, analysis and "
               "sample data, with <font name='Courier'>main.py</font> as the single entry point."]) \
    + [Paragraph("Task flow", H2), img(P("outputs", "flowchart.png"), 15 * cm),
       Paragraph("Flowchart - every action is validated, then processed by TaskManager, saved to JSON and "
                 "optionally analysed; any error returns to the menu", CAP)]

S += [Paragraph("3. Phase 2 - Task Implementation and File Storage", H1),
      Paragraph("Implemented in <font name='Courier'>tracker/manager.py</font> and "
                "<font name='Courier'>tracker/storage.py</font>:", B)] \
    + bullets(["<b>Add</b> - validates every field, assigns the next id, saves immediately.",
               "<b>Update</b> - change any field; marking Completed stamps the completion date, "
               "re-opening a task clears it.",
               "<b>Complete</b> - marks done and optionally records actual minutes.",
               "<b>Delete</b> and <b>Search</b> (case-insensitive over title, description, category).",
               "<b>Display</b> - filter by status/category/priority; sort by priority score, due date or id.",
               "<b>Persistence</b> - data survives restarts (tested); a missing or empty file is "
               "treated as no tasks; corrupted files raise a clear error instead of crashing."]) \
    + [Spacer(1, 4), img(P("outputs", "real_run1.png"), 15.5 * cm),
       Paragraph("Figure 1a - Real run: load sample data, list pending, add, search, complete, update", CAP),
       img(P("outputs", "real_analyze.png"), 15.5 * cm),
       Paragraph("Figure 1b - Real run: python main.py analyze (summary, category rates, insights, charts saved)", CAP)]

S += [PageBreak(), Paragraph("4. Phase 3 - Productivity Analysis and Visualization", H1),
      Paragraph("<font name='Courier'>tracker/analysis.py</font> converts the task list into a "
                "Pandas DataFrame, derives <i>days to complete</i> and <i>on-time</i> flags, "
                "and computes: completion rate, on-time rate, average days to complete, overdue "
                "count, estimate accuracy (actual / estimated minutes), completion rate by category "
                "and priority, and weekly completions (resampled by week). Insights are generated "
                "from these numbers as plain-English sentences.", B),
      Paragraph(f"Results on the sample data ({M['total_tasks']} tasks, 25 Nov - 9 Dec 2026)", H2),
      table([["Metric", "Value", "Interpretation"],
             ["Completion rate", f"{M['completion_rate']}% ({M['completed']} of {M['total_tasks']})", "Good follow-through; open tasks are mostly exam revision still in progress"],
             ["On-time rate", f"{M['on_time_rate']}%", "Most tasks finish by the due date"],
             ["Avg days to complete", f"{M['avg_days_to_complete']} days", "Short turnaround"],
             ["Overdue pending", f"{M['overdue']} tasks", "Backlog to clear first"],
             ["Estimate ratio", f"{M['estimate_ratio']}", "Tasks take about 12% longer than planned"],
             ["Best / weakest category", f"{M['best_category']} {M['category_rates'][M['best_category']]}% / {M['weakest_category']} {M['category_rates'][M['weakest_category']]}%", "Study has the most open tasks because exam revision is ongoing"],
             ["Weekly completions", " , ".join(str(x) for x in WK), "Output rises as exams approach"]],
            [4.6 * cm, 4.8 * cm, 6.6 * cm]), Spacer(1, 6)]
grid = []
items = [("completion_by_category", "Figure 2 - Completion rate by category"),
         ("weekly_trend", "Figure 3 - Tasks completed per week"),
         ("status_by_priority", "Figure 4 - Task status by priority"),
         ("estimate_vs_actual", "Figure 5 - Estimated vs actual time")]
cells = [[img(P("charts", f + ".png"), 8.2 * cm), Paragraph(c, CAP)] for f, c in items]
grid = Table([[cells[0][0], cells[1][0]], [cells[0][1], cells[1][1]],
              [cells[2][0], cells[3][0]], [cells[2][1], cells[3][1]]],
             colWidths=[8.5 * cm, 8.5 * cm])
grid.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("ALIGN", (0, 0), (-1, -1), "CENTER")]))
S.append(grid)

S += [PageBreak(), Paragraph("5. Phase 4 - Testing and Exception Handling", H1),
      Paragraph("A pytest suite of <b>44 test cases</b> covers valid, invalid and boundary inputs. "
                "All 44 pass.", B),
      table([["Type", "Examples tested", "Expected result"],
             ["Valid", "add/update/complete/delete, search, persistence across sessions, priority "
                       "sorting, CSV export, analysis and chart creation", "Works; data saved correctly"],
             ["Invalid", "empty / whitespace / non-text title, unknown category or priority, "
                         "'2026-13-45', '12/20/2026', 'tomorrow', non-numeric or negative minutes, "
                         "unknown or non-numeric id, unknown update field", "ValidationError or TaskNotFoundError with clear message"],
             ["Boundary", "title 80 vs 81 chars, minutes 1 / 1440 / 1441 / 0, leap day 2028-02-29 "
                          "vs 2027-02-29, today vs yesterday, whitespace normalisation", "Edges accepted, just-outside rejected"],
             ["Storage / system", "corrupted JSON, JSON that is not a list, empty file, missing file, "
                                  "analysis with no data or nothing completed", "StorageError / AnalysisError or safe empty result"]],
            [2.6 * cm, 9.2 * cm, 4.2 * cm]),
      Paragraph("Exception design", H2),
      Paragraph("All errors inherit from <font name='Courier'>TrackerError</font> "
                "(<font name='Courier'>ValidationError, TaskNotFoundError, StorageError, "
                "AnalysisError</font>). <font name='Courier'>main.py</font> catches them in one place "
                "and prints <font name='Courier'>Error: ...</font> with exit code 1, so users never "
                "see a Python traceback. In the interactive menu an error returns to the menu "
                "instead of ending the program.", B),
      img(P("outputs", "real_errors.png"), 15.5 * cm),
      Paragraph("Figure 6 - Errors handled gracefully from the command line (one-line messages, no traceback)", CAP),
      img(P("outputs", "real_tests.png"), 15.5 * cm),
      Paragraph("Figure 7 - pytest results: 44 passed", CAP)]

S += [PageBreak(), Paragraph("6. Phase 5 - Results, Demonstration and Conclusion", H1),
      Paragraph("How to run (also in README)", H2),
      Paragraph("<font name='Courier'>pip install -r requirements.txt</font><br/>"
                "<font name='Courier'>python main.py demo</font> - load 25 sample tasks<br/>"
                "<font name='Courier'>python main.py</font> - interactive menu<br/>"
                "<font name='Courier'>python main.py analyze</font> - metrics, insights, charts<br/>"
                "<font name='Courier'>python -m pytest -v</font> - run the tests", B),
      Paragraph("What the results show", H2)] \
    + bullets([f"{M['completion_rate']}% of tasks are completed and {M['on_time_rate']}% of those on time; "
               f"{M['overdue']} tasks are overdue - the system flags these as the first thing to clear.",
               f"Personal tasks have the highest completion rate ({M['category_rates']['Personal']}%) while Study "
               f"is lowest ({M['category_rates']['Study']}%) because exam revision is still open.",
               f"Tasks take about {round((M['estimate_ratio']-1)*100)}% longer than estimated (ratio "
               f"{M['estimate_ratio']}), so a time buffer is advisable.",
               f"Weekly completions went {WK[0]} -> {WK[1]} -> {WK[-1]}: light early on, busy as exams approach."]) \
    + [Paragraph("Limitations and future work", H2)] \
    + bullets(["The sample records are a hand-written history modelled on an exam-season routine "
               "(25 Nov - 9 Dec 2026) to demonstrate the analysis; they are not automatically logged data. "
               "Continued real use of the app would replace them.",
               "Possible extensions: recurring tasks, reminders, a Tkinter or web front end, and "
               "multi-user support."]) \
    + [Paragraph("Demonstration screenshots", H2),
       img(P("outputs", "real_menu.png"), 15.5 * cm),
       Paragraph("Figure 8 - Interactive menu: option 2 lists tasks sorted by priority score, option 0 exits", CAP),
       img(P("outputs", "real_charts_folder.png"), 13 * cm),
       Paragraph("Figure 9 - The four generated charts in the charts/ folder", CAP),
       img(P("outputs", "real_chart_open.png"), 15.5 * cm),
       Paragraph("Figure 10 - A generated chart (tasks completed per week) opened full size", CAP),
       Paragraph("Conclusion", H2),
       Paragraph("The project meets all five phases: planned data model and priority rules, "
                 "complete task management with file storage, Pandas analysis with labelled charts "
                 "and insights, thorough testing with graceful error handling, and full "
                 "documentation. It runs as a single application from <font name='Courier'>main.py</font>.", B),
       Paragraph("Source code and README: see the accompanying project / GitHub repository.", B)]

def footer(c, d):
    c.saveState(); c.setFont("Helvetica", 8); c.setFillColor(colors.grey)
    c.drawString(2 * cm, 1.2 * cm, "Productivity Tracker - Capstone Report")
    c.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Page {d.page}"); c.restoreState()

out = P("Capstone_Report.pdf")
SimpleDocTemplate(out, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.8 * cm,
                  bottomMargin=2 * cm, title="Productivity Tracker - Capstone Report",
                  author="Navaditya").build(S, onFirstPage=footer, onLaterPages=footer)
print(out)
