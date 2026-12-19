"""Apply curation batch files to the master workbook.

Batch file format (data/curation/*.txt), one row per line:

    RX ISSCC2023_12.2 | Link_type=IM/DD; Node_nm=16; Rate_Gbps=100; Notes=free text, no semicolons
    TX JSSC2023_Talkhooncheh | ER_dB=3.2; Evidence=Full text (auto)

Lines starting with # are comments. A value of "-" clears the cell.  An unknown ID is an
error unless the line starts with "+" (e.g. "+RX ISSCC2023_12.2-b | ...") which creates a new
row for an extra design point.
Evidence defaults to "Full text (auto)" when a line sets any performance value and the
line does not set Evidence itself (metadata-only fixes leave Evidence unchanged).

    python scripts/apply_patch.py data/curation/batch01.txt [more files]
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import schema as S  # noqa: E402
import workbook as W  # noqa: E402

META = {"Venue", "Year", "Paper", "DOI", "Title", "Authors", "Affiliation", "Same_chip", "Source"}
LINE = re.compile(r"^(\+?)(TX|RX|TRX)\s+(\S+)\s*\|\s*(.*)$")


def parse(path: Path):
    updates = {s: [] for s in S.SHEETS}
    errors = []
    for n, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = LINE.match(line)
        if not m:
            errors.append(f"{path.name}:{n}: cannot parse")
            continue
        plus, sheet, rid, body = m.groups()
        vals = {}
        note = re.search(r"(?:^|;)\s*Notes=(.*)$", body)   # Notes= takes the rest of the line verbatim
        if note:
            vals["Notes"] = note.group(1).strip()
            body = body[: note.start()]
        for part in re.split(r";\s*(?=[A-Za-z_][A-Za-z0-9_]*\s*=)", body):   # ';' inside a value is kept
            if not part.strip():
                continue
            if "=" not in part:
                errors.append(f"{path.name}:{n}: '{part.strip()}' has no '='")
                continue
            k, v = part.split("=", 1)
            k, v = k.strip(), v.strip()
            if k not in S.columns(sheet):
                errors.append(f"{path.name}:{n}: unknown column {k} for {sheet}")
                continue
            if k in S.NUMERIC[sheet] and v != "-":
                try:
                    float(v)
                except ValueError:
                    errors.append(f"{path.name}:{n}: {k}={v} is not a number")
                    continue
            vals[k] = v
        if any(v != "-" for k, v in vals.items() if k not in META) and "Evidence" not in vals:
            vals["Evidence"] = "Full text (auto)"
        updates[sheet].append((rid, vals, bool(plus), f"{path.name}:{n}"))
    return updates, errors


def main(files):
    all_updates = {s: [] for s in S.SHEETS}
    errs = []
    for f in files:
        u, e = parse(Path(f))
        errs += e
        for s in u:
            all_updates[s] += u[s]
    if errs:
        print("\n".join(errs))
        sys.exit("Fix the errors above; nothing was written.")
    known = {s: set(W.ids(s)) for s in S.SHEETS}
    bad = [f"{where}: {s}:{rid} not in master (prefix the line with + to add a row)"
           for s in all_updates for rid, _, plus, where in all_updates[s] if rid not in known[s] and not plus]
    if bad:
        print("\n".join(bad))
        sys.exit("Unknown IDs; nothing was written.")
    new = [(s, rid) for s in all_updates for rid, _, _, _ in all_updates[s] if rid not in known[s]]
    changed, added, warn = W.apply_updates({s: [(rid, v) for rid, v, _, _ in all_updates[s]] for s in all_updates})
    for w in warn:
        print("warning:", w)
    for s, rid in new:
        print(f"new row {s}:{rid}")
    print(f"{changed} cells written, {added} new rows -> {W.MASTER.name}")


if __name__ == "__main__":
    main(sys.argv[1:])
