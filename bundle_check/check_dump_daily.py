"""
Check daily bundle dump for issues and write a two-sheet Excel report.

Usage (Windows):
    Double-click run_check.bat, or from a command prompt:
    pip install pandas openpyxl
    python check_dump_daily.py
With no argument it reads DEFAULT_CSV below. Pass another path to check a different file.

Output: "<input name> - issues.xlsx" next to the CSV.

Accepted input:
  * Wide format from the pivot query:
        BUNDEL_Origin_ID, 2026-09-20_initial, 2026-09-20_current, 2026-09-20_used, ...
    Missing days may contain "Notfound", "NULL" or be empty.
  * Raw export of dump_sep (one row per subscriber per day), with at least
        BUNDEL_Origin_ID, dump_date, INTIAL_Balance, current_balance, used_balance
    It is summed per bundle per day first.

Sheet 1 "Disappearing Customers"
  Every bundle with at least one day not found, with a Status column:
    Issue - disappeared and came back   missing day(s) in the middle of the week
    Issue - disappeared without usage   stopped appearing and never had used balance
    Finished - no issue                 had used balance, then stopped appearing
                                        until the end of the week
    Started later - no issue            only missing at the start (new bundle)

Sheet 2 "Initial Changed"
  Every bundle whose summed initial balance is not the same on all days it was found.
"""

import re
import sys
from pathlib import Path

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

DEFAULT_CSV = r"C:\Users\ibrahim.deia\Downloads\check dump daily.csv"

WIDE_COL = re.compile(r"^(\d{4}-\d{2}-\d{2})_(initial|current|used)$", re.IGNORECASE)
MISSING_TEXT = {"", "notfound", "not found", "null", "none", "nan", "\\n"}
KINDS = ("initial", "current", "used")

ISSUE_GAP = "Issue - disappeared and came back"
ISSUE_NO_USE = "Issue - disappeared without usage"
FINISHED = "Finished - no issue"
STARTED_LATER = "Started later - no issue"


def to_number(value):
    """Return a float, or None when the cell means 'not found'."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    text = str(value).strip().replace(",", "")
    if text.lower() in MISSING_TEXT:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def load(path):
    """Return (bundles, dates, data) where data[bundle][date][kind] = float or None."""
    df = None
    for enc in ("utf-8-sig", "cp1256", "cp1252"):
        try:
            # sep=None sniffs comma, semicolon or tab separators.
            df = pd.read_csv(path, dtype=str, keep_default_na=False, encoding=enc,
                             sep=None, engine="python")
            break
        except UnicodeDecodeError:
            continue
    if df is None:
        sys.exit(f"Could not read {path}: unknown text encoding.")
    df.columns = [c.strip() for c in df.columns]
    lower = {c.lower(): c for c in df.columns}

    id_col = lower.get("bundel_origin_id")
    if id_col is None:
        sys.exit(f"Column BUNDEL_Origin_ID not found. Columns are: {list(df.columns)}")

    wide = {}
    for col in df.columns:
        m = WIDE_COL.match(col)
        if m:
            wide[(m.group(1), m.group(2).lower())] = col

    if wide:
        dates = sorted({d for d, _ in wide})
        data = {}
        for _, row in df.iterrows():
            bid = row[id_col].strip()
            data[bid] = {
                d: {k: to_number(row[wide[(d, k)]]) if (d, k) in wide else None for k in KINDS}
                for d in dates
            }
        return list(data), dates, data

    # Raw format: aggregate per bundle per day.
    need = {"dump_date": "dump_date", "intial_balance": "initial",
            "current_balance": "current", "used_balance": "used"}
    missing = [n for n in need if n not in lower]
    if missing:
        sys.exit(f"Input is neither the wide pivot nor the raw table. Missing columns: {missing}")

    raw = pd.DataFrame({
        "bid": df[id_col].str.strip(),
        "date": pd.to_datetime(df[lower["dump_date"]], errors="coerce").dt.strftime("%Y-%m-%d"),
    })
    for src, kind in list(need.items())[1:]:
        raw[kind] = df[lower[src]].map(to_number).astype(float)
    raw = raw.dropna(subset=["date"])
    summed = raw.groupby(["bid", "date"])[list(KINDS)].sum(min_count=1)

    dates = sorted(raw["date"].unique())
    data = {bid: {d: {k: None for k in KINDS} for d in dates} for bid in raw["bid"].unique()}
    for (bid, d), vals in summed.iterrows():
        data[bid][d] = {k: (None if pd.isna(vals[k]) else float(vals[k])) for k in KINDS}
    return list(data), dates, data


def is_found(day):
    return any(day[k] is not None for k in KINDS)


def classify(days, dates):
    """Return (status, missing_dates) or None when no day is missing."""
    found = [is_found(days[d]) for d in dates]
    missing = [d for d, f in zip(dates, found) if not f]
    if not missing or not any(found):
        return None if not missing else (ISSUE_NO_USE, missing)

    first = found.index(True)
    last = len(found) - 1 - found[::-1].index(True)

    if not all(found[first:last + 1]):
        return ISSUE_GAP, missing
    if last < len(dates) - 1:
        had_usage = any((days[d]["used"] or 0) > 0 for d in dates[first:last + 1])
        return (FINISHED if had_usage else ISSUE_NO_USE), missing
    return STARTED_LATER, missing


def initial_change(days, dates):
    """Return a description of initial-balance changes, or None."""
    seen = [(d, days[d]["initial"]) for d in dates if days[d]["initial"] is not None]
    changes = [f"{d0}: {fmt(v0)} -> {d1}: {fmt(v1)}"
               for (d0, v0), (d1, v1) in zip(seen, seen[1:]) if v0 != v1]
    if not changes:
        return None
    values = [v for _, v in seen]
    return min(values), max(values), "; ".join(changes)


def fmt(v):
    return int(v) if v is not None and float(v).is_integer() else v


def day_cells(days, dates):
    cells = []
    for d in dates:
        for k in KINDS:
            v = days[d][k]
            cells.append("Notfound" if not is_found(days[d]) else fmt(v))
    return cells


RED = PatternFill("solid", fgColor="F8CBAD")
GREEN = PatternFill("solid", fgColor="C6EFCE")
GREY = PatternFill("solid", fgColor="D9D9D9")
YELLOW = PatternFill("solid", fgColor="FFEB9C")
HEAD = PatternFill("solid", fgColor="1F4E78")


def style_sheet(ws, n_lead, dates):
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = HEAD
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[1].height = 32
    ws.freeze_panes = ws.cell(row=2, column=n_lead + 1)
    ws.auto_filter.ref = ws.dimensions
    for i, col in enumerate(ws.columns, start=1):
        width = max(len(str(c.value)) if c.value is not None else 0 for c in col)
        ws.column_dimensions[get_column_letter(i)].width = min(max(width + 2, 10), 60)
    for row in ws.iter_rows(min_row=2, min_col=n_lead + 1):
        for cell in row:
            if cell.value == "Notfound":
                cell.fill = GREY


def main():
    src = Path(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_CSV)
    if not src.is_file():
        sys.exit(f"File not found: {src}\nCheck the name and folder, or pass the path as an argument.")
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else src.with_name(f"{src.stem} - issues.xlsx")

    bundles, dates, data = load(src)
    day_headers = [f"{d}_{k}" for d in dates for k in KINDS]

    order = {ISSUE_GAP: 0, ISSUE_NO_USE: 1, FINISHED: 2, STARTED_LATER: 3}
    s1 = []
    for bid in bundles:
        res = classify(data[bid], dates)
        if res:
            status, missing = res
            s1.append([bid, status, len(missing), ", ".join(missing)] + day_cells(data[bid], dates))
    s1.sort(key=lambda r: (order[r[1]], r[0]))
    s1_df = pd.DataFrame(s1, columns=["BUNDEL_Origin_ID", "Status", "Days not found",
                                      "Dates not found"] + day_headers)

    s2 = []
    for bid in bundles:
        res = initial_change(data[bid], dates)
        if res:
            lo, hi, changes = res
            s2.append([bid, fmt(lo), fmt(hi), changes] + day_cells(data[bid], dates))
    s2_df = pd.DataFrame(s2, columns=["BUNDEL_Origin_ID", "Min initial", "Max initial",
                                      "Changes"] + day_headers)

    with pd.ExcelWriter(out, engine="openpyxl") as xw:
        s1_df.to_excel(xw, sheet_name="Disappearing Customers", index=False)
        s2_df.to_excel(xw, sheet_name="Initial Changed", index=False)

        ws = xw.sheets["Disappearing Customers"]
        style_sheet(ws, 4, dates)
        for row in ws.iter_rows(min_row=2, max_col=2):
            row[1].fill = RED if row[1].value.startswith("Issue") else GREEN

        ws = xw.sheets["Initial Changed"]
        style_sheet(ws, 4, dates)
        init_cols = [5 + i * 3 for i in range(len(dates))]
        for r in range(2, ws.max_row + 1):
            prev = None
            for c in init_cols:
                v = ws.cell(row=r, column=c).value
                if v == "Notfound" or v is None:
                    continue
                if prev is not None and v != prev:
                    ws.cell(row=r, column=c).fill = YELLOW
                prev = v

    counts = s1_df["Status"].value_counts()
    print(f"Read {len(bundles)} bundles over {len(dates)} days ({dates[0]} to {dates[-1]}).")
    print("Sheet 'Disappearing Customers':")
    for status in order:
        print(f"  {status:<36} {counts.get(status, 0)}")
    print(f"Sheet 'Initial Changed': {len(s2_df)} bundles")
    print(f"Saved: {out}")


if __name__ == "__main__":
    main()
