"""Read / write the master workbook xls/OpticalSurvey.xlsx (the single source of truth)."""
from __future__ import annotations

import re
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.comments import Comment
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

import schema as S

REPO = Path(__file__).resolve().parents[1]
MASTER = REPO / "xls" / "OpticalSurvey.xlsx"
DATA_SHEETS = ("TX", "RX", "TRX")

_HDR_FILL = {"common": "1F3864", "perf": "1E6E5A", "evid": "595959"}
_WIDE = {"Title": 58, "Notes": 60, "Source": 46, "Power_scope": 30, "Authors": 22, "Affiliation": 22,
         "Equalization": 18, "Driver_type": 18, "Same_chip": 16, "ID": 20, "Reach": 16, "TX_device": 14,
         "RX_PD": 14, "BER": 12, "Modulation": 11, "Integration": 15, "Link_type": 11, "Technology": 12}

README = [
    ("Optical Transceiver Performance Survey", "title"),
    ("Murmann ADC-survey-style database of optical TX, RX and TRX circuits from ISSCC (2008-2026) and JSSC (2006-2025, plus legacy 2000-2005 and 2026 rows), read from the full text.", ""),
    ("Other venues include RFIC and IEDM (2007–2026 search window). The Evidence column distinguishes full papers from abstracts. Screening also lists device and platform papers.", ""),
    ("", ""),
    ("This workbook is the master. Edit it directly; scripts/build.py reads it and regenerates data/*.csv, plots/ and docs/index.html.", "b"),
    ("Close the workbook in Excel before running any script (Windows locks open files).", ""),
    ("", ""),
    ("Sheets", "h"),
    ("TX  - optical transmitters and drivers (VCSEL, DML, EML/EAM, MZM, MRM, LED); one row per published design point.", ""),
    ("RX  - TIAs, optical receiver front-ends and complete receivers (incl. coherent and burst-mode).", ""),
    ("TRX - complete optical links / transceivers, incl. DSP-based PAM4 and coherent front-ends (Platform column).", ""),
    ("Screening - every ISSCC/JSSC full-text keyword hit and every Crossref candidate from the other venues, with the include / related / exclude decision and reason.", ""),
    ("Fields - definition and unit of every column (also shown as a comment on each header cell).", ""),
    ("", ""),
    ("Conventions", "h"),
    ("Rate_Gbps, Power_mW and Energy_pJb are per lane, for the blocks named in Power_scope. Never mix scopes when comparing.", ""),
    ("A blank cell means not reported / not yet extracted - never zero.", ""),
    ("Every DOI cell is a link to the paper (https://doi.org/...); the scripts refresh the links whenever they save the workbook.", ""),
    ("Bounds (e.g. BER<1e-12, BW>50 GHz): numeric cell holds the bound, Notes say it is a bound.", ""),
    ("Same_chip links conference and journal versions of the same chip (e.g. ISSCC or VLSI paper and its JSSC extension; several IDs separated by ;) so plots can count each chip once.", ""),
    ("Evidence: Pending (not yet extracted) / Abstract only / Full text (auto) = read by the curator from the paper text / Full text (cross-checked) = every number also located in the source pages by scripts/crosscheck.py / Human verified = checked by a person.", ""),
    ("ISSCC digest comparison tables are images, so ISSCC values come from the paper body text; check figures when verifying.", ""),
    ("", ""),
    ("Adding a paper", "h"),
    ("Add a row in the right sheet with a unique ID (ISSCC<year>_<paper>, or <VENUE><year>_<FirstAuthor> such as JSSC2024_Kim, VLSI2023_Lee, TCASII2025_Ma), fill what the paper reports, set Evidence, then run: python scripts/build.py", ""),
]


def save(wb, path):
    """Save without the personal names Excel stores in the file properties (the workbook is public)."""
    wb.properties.creator = "Optical Transceiver Performance Survey"
    wb.properties.lastModifiedBy = None
    wb.save(path)


def _style_sheet(ws, cols):
    hdr_font = Font(bold=True, color="FFFFFF")
    common = {c[0] for c in S.COMMON}
    evid = {c[0] for c in S.EVID}
    for j, (name, unit, desc, kind) in enumerate(cols, start=1):
        cell = ws.cell(row=1, column=j)
        grp = "common" if name in common else "evid" if name in evid else "perf"
        cell.fill = PatternFill("solid", fgColor=_HDR_FILL[grp])
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        txt = f"{name}" + (f" [{unit}]" if unit else "") + f"\n{desc}"
        if isinstance(kind, list):
            txt += "\nSuggested: " + ", ".join(kind)
        cell.comment = Comment(txt, "survey")
        ws.column_dimensions[get_column_letter(j)].width = _WIDE.get(name, 10 if kind == "num" else 12)
        if isinstance(kind, list):
            dv = DataValidation(type="list", formula1='"' + ",".join(kind) + '"', allow_blank=True,
                                showErrorMessage=False)
            dv.add(f"{get_column_letter(j)}2:{get_column_letter(j)}2000")
            ws.add_data_validation(dv)
    ws.row_dimensions[1].height = 30
    ws.freeze_panes = "B2"
    last = get_column_letter(len(cols))
    ws.auto_filter.ref = f"A1:{last}{max(2, ws.max_row)}"
    ev = get_column_letter([c[0] for c in cols].index("Evidence") + 1)
    rng = f"A2:{last}2000"
    for val, color in (("Human verified", "E2EFDA"), ("Full text (cross-checked)", "EEF5E6"), ("Full text (auto)", "FFF9E5"),
                       ("Abstract only", "FCE4D6"), ("Pending", "EDEDED")):
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'${ev}2="{val}"'], fill=PatternFill("solid", fgColor=color)))


def _put(ws, r, j, v, numeric):
    if v in (None, ""):
        return
    if isinstance(v, str):
        v = ILLEGAL_CHARACTERS_RE.sub("", v)
    if numeric:
        try:
            v = float(v)
            v = int(v) if v.is_integer() and abs(v) < 1e9 else v
        except (TypeError, ValueError):
            pass
    ws.cell(row=r, column=j, value=v)


def write_readme(ws):
    """(Re)write the README sheet from README."""
    ws.delete_rows(1, ws.max_row)
    for i, (txt, kind) in enumerate(README, start=1):
        c = ws.cell(row=i, column=1, value=txt)
        c.font = Font(bold=True, size=16) if kind == "title" else \
            Font(bold=True, size=12, color="1F3864") if kind == "h" else Font(bold=kind == "b")
    ws.column_dimensions["A"].width = 150


SCREEN_COLS = ["Venue", "Year", "Paper", "DOI", "Title", "Decision", "Category", "Reason", "Hits", "Source"]
_LINK_FONT = Font(color="0563C1", underline="single")


def link_dois(wb) -> int:
    """Make every DOI cell on the data sheets and the Screening sheet a clickable https://doi.org/ link.
    Called before every save, so links follow added, moved or edited rows. Returns the number of links."""
    n = 0
    for name in (*DATA_SHEETS, "Screening"):
        if name not in wb.sheetnames:
            continue
        ws = wb[name]
        hdr = [c.value for c in ws[1]]
        if "DOI" not in hdr:
            continue
        j = hdr.index("DOI") + 1
        for r in range(2, ws.max_row + 1):
            c = ws.cell(row=r, column=j)
            d = str(c.value or "").strip()
            if d.lower().startswith("10."):
                c.hyperlink = "https://doi.org/" + d    # re-set every time: also refreshes the cell reference
                c.font = _LINK_FONT
                n += 1
            elif c.hyperlink is not None:
                c.hyperlink = None
                c.font = Font()
    return n


def append_screening(rows: list, path: Path = MASTER) -> int:
    """Append screening decisions (dicts with SCREEN_COLS keys); rows whose DOI is already on the
    Screening sheet are updated in place, so the call can be repeated. Returns rows added."""
    ensure_closed(path)
    wb = load_workbook(path)
    ws = wb["Screening"]
    hdr = [c.value for c in ws[1]]
    jd = hdr.index("DOI") + 1
    at = {str(ws.cell(row=r, column=jd).value or "").lower(): r for r in range(2, ws.max_row + 1)}
    added = 0
    for x in rows:
        doi = str(x.get("DOI", "")).lower()
        r = at.get(doi) if doi else None
        if r is None:
            r = ws.max_row + 1
            at[doi] = r
            added += 1
        for j, n in enumerate(hdr, start=1):
            if n in x:
                v = x[n]
                ws.cell(row=r, column=j).value = ILLEGAL_CHARACTERS_RE.sub("", v) if isinstance(v, str) else v
    ws.auto_filter.ref = f"A1:{get_column_letter(len(hdr))}{ws.max_row}"
    link_dois(wb)
    save(wb, path)
    return added


def write_master(rows: dict, screening: list):
    wb = Workbook()
    ws = wb.active
    ws.title = "README"
    write_readme(ws)
    for sheet in DATA_SHEETS:
        cols = S.SHEETS[sheet]
        ws = wb.create_sheet(sheet)
        names = [c[0] for c in cols]
        ws.append(names)
        for i, r in enumerate(rows[sheet], start=2):
            for j, n in enumerate(names, start=1):
                _put(ws, i, j, r.get(n, ""), n in S.NUMERIC[sheet])
        _style_sheet(ws, cols)
    ws = wb.create_sheet("Screening")
    names = SCREEN_COLS
    ws.append(names)
    for r in screening:
        ws.append([ILLEGAL_CHARACTERS_RE.sub("", v) if isinstance(v, str) else v for v in (r[n] for n in names)])
    for j, w in enumerate([8, 7, 7, 26, 90, 10, 10, 34, 10, 60], start=1):
        ws.column_dimensions[get_column_letter(j)].width = w
        ws.cell(row=1, column=j).font = Font(bold=True, color="FFFFFF")
        ws.cell(row=1, column=j).fill = PatternFill("solid", fgColor=_HDR_FILL["common"])
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:J{ws.max_row}"
    ws = wb.create_sheet("Fields")
    ws.append(["Sheet", "Column", "Unit", "Definition", "Suggested values"])
    for sheet in DATA_SHEETS:
        for name, unit, desc, kind in S.SHEETS[sheet]:
            ws.append([sheet, name, unit, desc, ", ".join(kind) if isinstance(kind, list) else kind])
        for name, unit, desc in S.DERIVED[sheet]:
            ws.append([sheet, name, unit, desc + " (computed by build.py, not in the sheet)", "derived"])
    for j, w in enumerate([7, 18, 10, 90, 60], start=1):
        ws.column_dimensions[get_column_letter(j)].width = w
        ws.cell(row=1, column=j).font = Font(bold=True)
    ws.freeze_panes = "A2"
    MASTER.parent.mkdir(exist_ok=True)
    link_dois(wb)
    save(wb, MASTER)


def read_sheet(sheet: str, path: Path = MASTER) -> list[dict]:
    wb = load_workbook(path, data_only=True, read_only=True)
    ws = wb[sheet]
    it = ws.iter_rows(values_only=True)
    hdr = [h for h in next(it)]
    out = []
    for row in it:
        if not row or all(v in (None, "") for v in row):
            continue
        out.append({h: ("" if v is None else v) for h, v in zip(hdr, row) if h})
    wb.close()
    return out


def ensure_closed(path: Path = MASTER):
    """Refuse to write while Excel has the workbook open (Excel keeps a ~$name lock file next to it):
    a save from Excel would silently overwrite script changes, and vice versa."""
    lock = path.with_name("~$" + path.name)
    if lock.exists():
        raise SystemExit(f"{path.name} is open in Excel ({lock.name} exists). Save and close it, then run again.")


def apply_updates(updates: dict, path: Path = MASTER) -> tuple[int, int, list]:
    """updates: {sheet: [(ID, {col: value})]}. Updates cells in place (keeps user formatting),
    appends unknown IDs as new rows. Returns (changed_cells, new_rows, warnings)."""
    ensure_closed(path)
    wb = load_workbook(path)
    changed = added = 0
    warn = []
    for sheet, items in updates.items():
        ws = wb[sheet]
        hdr = [c.value for c in ws[1]]
        col = {h: j + 1 for j, h in enumerate(hdr) if h}
        idrow = {ws.cell(row=r, column=1).value: r for r in range(2, ws.max_row + 1) if ws.cell(row=r, column=1).value}
        for rid, vals in items:
            if rid not in idrow:
                r = ws.max_row + 1
                ws.cell(row=r, column=1, value=rid)
                idrow[rid] = r
                added += 1
            r = idrow[rid]
            for k, v in vals.items():
                if k not in col:
                    warn.append(f"{sheet}:{rid}: unknown column {k}")
                    continue
                if v == "-":     # explicit clear
                    ws.cell(row=r, column=col[k]).value = None   # ws.cell(value=None) would be a no-op
                else:
                    _put(ws, r, col[k], v, k in S.NUMERIC[sheet])
                changed += 1
        ws.auto_filter.ref = f"A1:{get_column_letter(len(hdr))}{ws.max_row}"
    link_dois(wb)
    save(wb, path)
    return changed, added, warn


def ids(sheet: str) -> list[str]:
    return [r["ID"] for r in read_sheet(sheet)]


_ = re  # keep import for callers
