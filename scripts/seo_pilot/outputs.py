"""Every report is written to BOTH Google Sheets and Excel with the same layout.

A Report is an ordered set of tabs. Each tab is a list of dict rows; the keys of
the first row (or an explicit column list) become the header. The same tabs,
headers, order and number formats go to the .xlsx file and to the Google Sheet.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

HEADER_FILL = "1F3A5F"
HEADER_FONT = "FFFFFF"
MAX_SHEET_CELL = 50000  # Google Sheets cell character limit

PERCENT_COLS = {"ctr", "ctr_prev", "share", "impression_share", "coverage_pct", "change_pct"}
DECIMAL_COLS = {"position", "position_prev", "avg_position", "position_change", "score"}


@dataclass
class Tab:
    name: str
    rows: list[dict]
    columns: list[str] | None = None
    note: str = ""

    def header(self) -> list[str]:
        if self.columns:
            return self.columns
        cols: list[str] = []
        for r in self.rows:
            for k in r:
                if k not in cols:
                    cols.append(k)
        return cols

    def matrix(self) -> list[list[Any]]:
        cols = self.header()
        out: list[list[Any]] = []
        if self.note:
            out.append([self.note])
        out.append([_title(c) for c in cols])
        for r in self.rows:
            out.append([_cell(r.get(c, "")) for c in cols])
        return out


@dataclass
class Report:
    title: str
    site: str
    tabs: list[Tab] = field(default_factory=list)
    generated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))

    def add(self, name: str, rows: list[dict], columns: list[str] | None = None, note: str = "") -> "Report":
        if len(name) > 31:
            raise ValueError(f"Tab name too long for Excel (31 max): {name}")
        self.tabs.append(Tab(name, rows, columns, note))
        return self

    def tab(self, name: str) -> Tab:
        return next(t for t in self.tabs if t.name == name)


def _title(col: str) -> str:
    special = {"ctr": "CTR", "url": "URL", "ga4": "GA4", "yoy": "YoY", "cwv": "CWV", "lcp_ms": "LCP (ms)",
               "inp_ms": "INP (ms)", "cls": "CLS", "pct": "%", "kw": "Keyword"}
    return " ".join(special.get(p, p.capitalize()) for p in col.split("_"))


def _cell(value: Any) -> Any:
    if isinstance(value, (list, tuple, set)):
        value = ", ".join(str(v) for v in value)
    if isinstance(value, dict):
        value = "; ".join(f"{k}: {v}" for k, v in value.items())
    if isinstance(value, str) and len(value) > MAX_SHEET_CELL:
        value = value[: MAX_SHEET_CELL - 20] + " …[truncated]"
    if isinstance(value, float) and value != value:  # NaN
        return ""
    return value


# ---------------------------------------------------------------- Excel
def write_excel(report: Report, path: Path | str) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    wb.remove(wb.active)
    for tab in report.tabs:
        ws = wb.create_sheet(tab.name)
        matrix = tab.matrix()
        header_row = 2 if tab.note else 1
        for row in matrix:
            ws.append(row)
        if tab.note:
            ws.cell(row=1, column=1).font = Font(italic=True, color="555555")
        cols = tab.header()
        for idx, col in enumerate(cols, start=1):
            cell = ws.cell(row=header_row, column=idx)
            cell.font = Font(bold=True, color=HEADER_FONT)
            cell.fill = PatternFill("solid", fgColor=HEADER_FILL)
            cell.alignment = Alignment(vertical="center", wrap_text=True)
            fmt = "0.00%" if col in PERCENT_COLS or col.endswith("_pct") else "0.0" if col in DECIMAL_COLS else None
            width = max([len(str(cell.value))] + [len(str(r[idx - 1])) for r in matrix[header_row:] if len(r) >= idx] + [8])
            ws.column_dimensions[get_column_letter(idx)].width = min(width + 2, 60)
            if fmt:
                for r in range(header_row + 1, ws.max_row + 1):
                    ws.cell(row=r, column=idx).number_format = fmt
        ws.freeze_panes = ws.cell(row=header_row + 1, column=1)
        if cols and tab.rows:
            ws.auto_filter.ref = f"A{header_row}:{get_column_letter(len(cols))}{ws.max_row}"
    about = wb.create_sheet("About")
    for row in (["Report", report.title], ["Site", report.site], ["Generated", report.generated_at],
                ["Tool", "seo-pilot"]):
        about.append(row)
    wb.save(path)
    return path


# ---------------------------------------------------------------- Google Sheets
def write_sheets(report: Report, client, spreadsheet_id: str, prefix: str = "") -> list[str]:
    """Write every tab to the Google Sheet, creating tabs as needed. Returns tab names written."""
    meta = client.sheets_meta(spreadsheet_id)
    existing = {s["properties"]["title"]: s["properties"]["sheetId"] for s in meta.get("sheets", [])}
    names = [f"{prefix}{t.name}"[:100] for t in report.tabs]
    missing = [n for n in names if n not in existing]
    if missing:
        resp = client.sheets_batch_update(spreadsheet_id, [{"addSheet": {"properties": {"title": n}}} for n in missing])
        for reply in resp.get("replies", []):
            props = reply.get("addSheet", {}).get("properties", {})
            if props:
                existing[props["title"]] = props["sheetId"]
    fmt_requests = []
    for tab, name in zip(report.tabs, names):
        client.sheets_write(spreadsheet_id, name, tab.matrix())
        header_row = 1 if tab.note else 0
        sid = existing.get(name)
        if sid is None:
            continue
        fmt_requests += [
            {"updateSheetProperties": {"properties": {"sheetId": sid, "gridProperties": {"frozenRowCount": header_row + 1}},
                                       "fields": "gridProperties.frozenRowCount"}},
            {"repeatCell": {"range": {"sheetId": sid, "startRowIndex": header_row, "endRowIndex": header_row + 1},
                            "cell": {"userEnteredFormat": {"textFormat": {"bold": True, "foregroundColor": _rgb(HEADER_FONT)},
                                                           "backgroundColor": _rgb(HEADER_FILL)}},
                            "fields": "userEnteredFormat(textFormat,backgroundColor)"}},
        ]
        for idx, col in enumerate(tab.header()):
            pattern = "0.00%" if col in PERCENT_COLS or col.endswith("_pct") else "0.0" if col in DECIMAL_COLS else None
            if pattern:
                fmt_requests.append({"repeatCell": {
                    "range": {"sheetId": sid, "startRowIndex": header_row + 1, "startColumnIndex": idx, "endColumnIndex": idx + 1},
                    "cell": {"userEnteredFormat": {"numberFormat": {"type": "NUMBER", "pattern": pattern}}},
                    "fields": "userEnteredFormat.numberFormat"}})
    if fmt_requests:
        client.sheets_batch_update(spreadsheet_id, fmt_requests)
    return names


def _rgb(hex_: str) -> dict:
    return {"red": int(hex_[0:2], 16) / 255, "green": int(hex_[2:4], 16) / 255, "blue": int(hex_[4:6], 16) / 255}


def publish(report: Report, cfg, slug: str, client=None, prefix: str = "") -> dict:
    """Write Excel always; write Sheets when a spreadsheet id and credentials exist."""
    stamp = report.generated_at[:10]
    xlsx = write_excel(report, Path(cfg.excel_dir) / f"{slug}-{stamp}.xlsx")
    result = {"excel": str(xlsx), "sheets": None, "sheets_error": None}
    if cfg.spreadsheet_id:
        try:
            if client is None:
                from .google_api import GoogleClient
                client = GoogleClient()
            result["sheets"] = write_sheets(report, client, cfg.spreadsheet_id, prefix=prefix)
        except Exception as exc:  # report the problem, keep the Excel copy
            result["sheets_error"] = str(exc)
    else:
        result["sheets_error"] = "No spreadsheet_id in config; Excel only."
    return result
