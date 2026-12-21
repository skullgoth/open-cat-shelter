# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Read and write the project's tables as Excel (.xlsx) files.

One table per workbook, on the first sheet: row 1 holds the column names, one
record per row below. Written files get a bold frozen header, a filter, column
widths that fit the text and clickable https links.
"""
import os

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

HEAD_FILL = PatternFill("solid", fgColor="DDE7F0")


def read_rows(path):
    """Return the records of the first sheet as a list of dicts (empty cells -> '')."""
    ws = load_workbook(path, read_only=True, data_only=True).worksheets[0]
    it = ws.iter_rows(values_only=True)
    head = [str(h).strip() if h is not None else "" for h in next(it)]
    rows = []
    for vals in it:
        if vals is None or all(v is None or str(v).strip() == "" for v in vals):
            continue
        rows.append({h: ("" if v is None else v) for h, v in zip(head, vals) if h})
    return rows


def columns(path):
    ws = load_workbook(path, read_only=True).worksheets[0]
    return [str(h).strip() for h in next(ws.iter_rows(max_row=1, values_only=True)) if h is not None]


def write_rows(path, header, rows, title="Sheet1", wrap=(), text=(), max_width=60):
    """rows: list of lists or dicts. Numbers stay numbers, except in `text` columns
    (references, codes); https strings become links."""
    wb = Workbook()
    ws = wb.active
    ws.title = title[:31]
    ws.append(list(header))
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = HEAD_FILL
    for r in rows:
        vals = [r.get(h, "") for h in header] if isinstance(r, dict) else list(r)
        ws.append([v if h in text else _num(v) for h, v in zip(header, vals)])
    widths = [len(str(h)) for h in header]
    for row in ws.iter_rows(min_row=2):
        for i, c in enumerate(row):
            if isinstance(c.value, str) and c.value.startswith("https://"):
                c.hyperlink = c.value
                c.font = Font(color="0563C1", underline="single")
            if header[i] in text:
                c.number_format = "@"
            if header[i] in wrap:
                c.alignment = Alignment(wrap_text=True, vertical="top")
            else:
                c.alignment = Alignment(vertical="top")
            widths[i] = max(widths[i], len(str(c.value or "")))
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = min(max(w + 2, 8), max_width)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    wb.save(path)


def _num(v):
    if isinstance(v, str):
        s = v.strip()
        if s and s.replace(".", "", 1).replace("-", "", 1).isdigit() and not (len(s) > 1 and s[0] == "0" and s[1] != "."):
            return int(s) if s.lstrip("-").isdigit() else float(s)
    return v
