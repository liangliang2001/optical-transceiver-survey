"""Row maintenance for the master workbook (rename / merge / delete rows).

    python scripts/maint.py rename RX JSSC2022_Bruccoleri JSSC2022_Bozorgi
    python scripts/maint.py merge  RX JSSC2022_Bruccoleri JSSC2022_Bozorgi   # copy non-empty cells of the
                                                                             # 2nd row into the 1st, delete the 2nd
    python scripts/maint.py delete RX JSSC2022_Bozorgi
    python scripts/maint.py normalize      # fold schema.ALIASES spellings, refresh drop-down lists,
                                           # README and Fields sheets
    python scripts/maint.py addcols        # insert columns added to schema.py (data kept), then normalize
    python scripts/maint.py screening data/curation/screen17_other_venues.csv
                                           # add / update Screening rows (matched by DOI)

Same_chip references to a renamed/merged ID are rewritten in all sheets.
"""
import sys
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

sys.path.insert(0, str(Path(__file__).resolve().parent))
import schema as S  # noqa: E402
import workbook as W  # noqa: E402


def _rows(ws):
    return {ws.cell(row=r, column=1).value: r for r in range(2, ws.max_row + 1) if ws.cell(row=r, column=1).value}


def _relink(wb, old, new):
    n = 0
    for s in W.DATA_SHEETS:
        ws = wb[s]
        hdr = [c.value for c in ws[1]]
        if "Same_chip" not in hdr:
            continue
        j = hdr.index("Same_chip") + 1
        for r in range(2, ws.max_row + 1):
            v = ws.cell(row=r, column=j).value
            if v and old in str(v).split(";"):
                parts = [new if p == old else p for p in str(v).split(";")]
                ws.cell(row=r, column=j, value=";".join(parts))
                n += 1
    return n


def rename(wb, sheet, old, new):
    ws = wb[sheet]
    rows = _rows(ws)
    if old not in rows:
        sys.exit(f"{sheet}:{old} not found")
    if new in rows:
        sys.exit(f"{sheet}:{new} already exists (use merge)")
    ws.cell(row=rows[old], column=1, value=new)
    print(f"renamed {sheet}:{old} -> {new}; {_relink(wb, old, new)} Same_chip links updated")


def merge(wb, sheet, keep, drop):
    ws = wb[sheet]
    rows = _rows(ws)
    for rid in (keep, drop):
        if rid not in rows:
            sys.exit(f"{sheet}:{rid} not found")
    rk, rd = rows[keep], rows[drop]
    n = 0
    for j in range(2, ws.max_column + 1):
        v = ws.cell(row=rd, column=j).value
        if v not in (None, ""):
            ws.cell(row=rk, column=j, value=v)
            n += 1
    ws.delete_rows(rd)
    print(f"merged {sheet}:{drop} into {keep} ({n} cells); {_relink(wb, drop, keep)} Same_chip links updated")


def delete(wb, sheet, rid):
    ws = wb[sheet]
    rows = _rows(ws)
    if rid not in rows:
        sys.exit(f"{sheet}:{rid} not found")
    ws.delete_rows(rows[rid])
    print(f"deleted {sheet}:{rid}")


def addcols(wb):
    """Insert the schema columns a sheet does not have yet, each after its schema predecessor, keeping every
    existing cell (and its formatting) in place; then restyle the header row and column widths."""
    from openpyxl.comments import Comment
    from openpyxl.styles import Alignment, Font, PatternFill
    for s in W.DATA_SHEETS:
        ws = wb[s]
        target = S.columns(s)
        added = []
        for k, name in enumerate(target):
            hdr = [c.value for c in ws[1]]
            if name in hdr:
                continue
            prev = next((target[i] for i in range(k - 1, -1, -1) if target[i] in hdr), None)
            pos = (hdr.index(prev) + 2) if prev else 1
            ws.insert_cols(pos)
            ws.cell(row=1, column=pos, value=name)
            added.append(name)
        hdr = [c.value for c in ws[1]]
        common = {c[0] for c in S.COMMON}
        evid = {c[0] for c in S.EVID}
        spec = {c[0]: c for c in S.SHEETS[s]}
        for j, name in enumerate(hdr, start=1):
            if name not in spec:
                continue
            _, unit, desc, kind = spec[name]
            cell = ws.cell(row=1, column=j)
            grp = "common" if name in common else "evid" if name in evid else "perf"
            cell.fill = PatternFill("solid", fgColor=W._HDR_FILL[grp])
            cell.font = Font(bold=True, color="FFFFFF")
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            txt = f"{name}" + (f" [{unit}]" if unit else "") + f"\n{desc}"
            if isinstance(kind, list):
                txt += "\nSuggested: " + ", ".join(kind)
            cell.comment = Comment(txt, "survey")
            ws.column_dimensions[get_column_letter(j)].width = W._WIDE.get(name, 10 if kind == "num" else 12)
        ws.auto_filter.ref = f"A1:{get_column_letter(len(hdr))}{ws.max_row}"
        print(f"{s}: {len(added)} columns added: {', '.join(added) or '-'}")


def normalize(wb):
    """Fold alias spellings into the schema's suggested values and rebuild the drop-down lists."""
    for s in W.DATA_SHEETS:
        ws = wb[s]
        hdr = [c.value for c in ws[1]]
        n = 0
        for (sheet, col), amap in S.ALIASES.items():
            if sheet not in ("*", s) or col not in hdr:
                continue
            j = hdr.index(col) + 1
            for r in range(2, ws.max_row + 1):
                v = ws.cell(row=r, column=j).value
                if isinstance(v, str) and v.strip() in amap:
                    ws.cell(row=r, column=j).value = amap[v.strip()]
                    n += 1
        ws.data_validations.dataValidation = []
        for name, _unit, _desc, kind in S.SHEETS[s]:
            if isinstance(kind, list) and name in hdr:
                L = get_column_letter(hdr.index(name) + 1)
                dv = DataValidation(type="list", formula1='"' + ",".join(kind) + '"', allow_blank=True,
                                    showErrorMessage=False)
                dv.add(f"{L}2:{L}2000")
                ws.add_data_validation(dv)
        from openpyxl.formatting.formatting import ConditionalFormattingList
        from openpyxl.formatting.rule import FormulaRule
        from openpyxl.styles import PatternFill
        ws.conditional_formatting = ConditionalFormattingList()
        ev = get_column_letter(hdr.index("Evidence") + 1)
        last = get_column_letter(len(hdr))
        for val, color in (("Human verified", "E2EFDA"), ("Full text (cross-checked)", "EEF5E6"),
                           ("Full text (auto)", "FFF9E5"), ("Abstract only", "FCE4D6"), ("Pending", "EDEDED")):
            ws.conditional_formatting.add(f"A2:{last}2000", FormulaRule(formula=[f'${ev}2="{val}"'],
                                                                        fill=PatternFill("solid", fgColor=color)))
        print(f"{s}: {n} cells normalized, drop-downs and evidence colours refreshed")
    if "README" in wb.sheetnames:
        W.write_readme(wb["README"])
        print("README sheet refreshed")
    if "Fields" in wb.sheetnames:   # rewrite the field definitions from schema.py
        ws = wb["Fields"]
        ws.delete_rows(2, ws.max_row)
        for s in W.DATA_SHEETS:
            for name, unit, desc, kind in S.SHEETS[s]:
                ws.append([s, name, unit, desc, ", ".join(kind) if isinstance(kind, list) else kind])
            for name, unit, desc in S.DERIVED[s]:
                ws.append([s, name, unit, desc + " (computed by build.py, not in the sheet)", "derived"])
        print("Fields sheet refreshed from schema.py")
    print(f"{W.link_dois(wb)} DOI cells linked to https://doi.org/")


def main(argv):
    W.ensure_closed()
    if argv[:1] == ["addcols"]:
        wb = load_workbook(W.MASTER)
        addcols(wb)
        normalize(wb)
        W.save(wb, W.MASTER)
        return
    if argv[:1] == ["normalize"]:
        wb = load_workbook(W.MASTER)
        normalize(wb)
        W.save(wb, W.MASTER)
        return
    if argv[:1] == ["screening"] and len(argv) == 2:
        import csv
        with open(argv[1], encoding="utf-8-sig", newline="") as f:
            rows = [dict(r) for r in csv.DictReader(f)]
        for r in rows:
            r.setdefault("Paper", "")
            r["Source"] = r.get("Source") or "Crossref + OpenAlex abstract"
            if str(r.get("Year", "")).isdigit():
                r["Year"] = int(r["Year"])
        n = W.append_screening(rows)
        print(f"{len(rows)} screening decisions, {n} new rows on the Screening sheet")
        return
    if len(argv) < 3 or argv[0] not in ("rename", "merge", "delete"):
        sys.exit(__doc__)
    wb = load_workbook(W.MASTER)
    cmd, sheet, *ids = argv
    {"rename": rename, "merge": merge, "delete": delete}[cmd](wb, sheet, *ids)
    W.link_dois(wb)
    W.save(wb, W.MASTER)


if __name__ == "__main__":
    main(sys.argv[1:])
