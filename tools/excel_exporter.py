"""
Excel Exporter — exports all tracked applications to a formatted .xlsx file
Columns: ID, Company, Role, Status, Match Score, Applied Date, URL, Missing Skills
"""

from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime


STATUS_COLORS = {
    "applied":    "DBEAFE",   # blue
    "interview":  "D1FAE5",   # green
    "offer":      "FEF08A",   # yellow
    "rejected":   "FEE2E2",   # red
    "withdrawn":  "F3F4F6",   # grey
}

SCORE_COLORS = {
    (8, 10): "D1FAE5",   # green — strong match
    (5,  7): "FEF9C3",   # yellow — partial match
    (0,  4): "FEE2E2",   # red — weak match
}


def _score_color(score: int) -> str:
    for (low, high), color in SCORE_COLORS.items():
        if low <= score <= high:
            return color
    return "FFFFFF"


def export_to_excel(applications: list[dict]) -> str:
    wb = Workbook()
    ws = wb.active
    ws.title = "Job Applications"

    # ── HEADER ────────────────────────────────────────────
    headers = [
        "ID", "Company", "Job Title", "Status", "Match Score",
        "Applied At", "Updated At", "Job URL",
        "Key Skills Required", "Missing Skills", "Recommendation"
    ]

    header_fill   = PatternFill("solid", fgColor="1A3560")
    header_font   = Font(bold=True, color="FFFFFF", size=11)
    center_align  = Alignment(horizontal="center", vertical="center", wrap_text=True)
    left_align    = Alignment(horizontal="left",   vertical="center", wrap_text=True)
    thin_border   = Border(
        left=Side(style="thin", color="CCCCCC"),
        right=Side(style="thin", color="CCCCCC"),
        top=Side(style="thin", color="CCCCCC"),
        bottom=Side(style="thin", color="CCCCCC")
    )

    ws.row_dimensions[1].height = 30
    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.fill      = header_fill
        cell.font      = header_font
        cell.alignment = center_align
        cell.border    = thin_border

    # ── DATA ROWS ─────────────────────────────────────────
    for row_idx, app in enumerate(applications, 2):
        score   = app.get("match_score", 0)
        status  = app.get("status", "applied")

        row_data = [
            app.get("id", ""),
            app.get("company", ""),
            app.get("job_title", ""),
            status.upper(),
            f"{score}/10",
            app.get("applied_at", ""),
            app.get("updated_at", ""),
            app.get("job_url", ""),
            ", ".join(app.get("key_skills", [])[:5]),
            ", ".join(app.get("missing_skills", [])[:3]),
            (app.get("match_reasons") or [""])[0] if app.get("match_reasons") else "",
        ]

        ws.row_dimensions[row_idx].height = 22

        for col_idx, value in enumerate(row_data, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.border    = thin_border
            cell.alignment = left_align if col_idx > 4 else center_align

            # Color status column
            if col_idx == 4:
                cell.fill = PatternFill("solid", fgColor=STATUS_COLORS.get(status, "FFFFFF"))
                cell.font = Font(bold=True, size=10)

            # Color score column
            if col_idx == 5:
                cell.fill = PatternFill("solid", fgColor=_score_color(score))
                cell.font = Font(bold=True, size=10)

    # ── COLUMN WIDTHS ─────────────────────────────────────
    col_widths = [8, 20, 28, 14, 12, 18, 18, 35, 40, 35, 45]
    for i, width in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = width

    # ── SUMMARY SHEET ─────────────────────────────────────
    ws2 = wb.create_sheet("Summary")
    ws2.column_dimensions["A"].width = 25
    ws2.column_dimensions["B"].width = 15

    from collections import Counter
    status_counts = Counter(a.get("status", "applied") for a in applications)
    scores = [a.get("match_score", 0) for a in applications if a.get("match_score", 0) > 0]

    summary_data = [
        ("Generated At",        datetime.now().strftime("%Y-%m-%d %H:%M")),
        ("Total Applications",  len(applications)),
        ("",                    ""),
        ("── By Status ──",     ""),
    ] + [(f"  {k.title()}", v) for k, v in status_counts.items()] + [
        ("",                    ""),
        ("── Match Scores ──",  ""),
        ("Average Score",       f"{round(sum(scores)/len(scores), 1)}/10" if scores else "N/A"),
        ("High Match (≥7)",     sum(1 for s in scores if s >= 7)),
        ("Strong Match (≥8)",   sum(1 for s in scores if s >= 8)),
    ]

    for row_i, (label, value) in enumerate(summary_data, 1):
        ws2.cell(row=row_i, column=1, value=label).font = Font(bold=("──" in str(label)), size=11)
        ws2.cell(row=row_i, column=2, value=value)

    # ── SAVE ──────────────────────────────────────────────
    out_path = "outputs/job_applications.xlsx"
    Path("outputs").mkdir(exist_ok=True)
    wb.save(out_path)
    return out_path
