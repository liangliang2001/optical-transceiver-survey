"""Evidence from external full papers. Page numbers count from 1 including repository covers.

Run python scripts/fulltext.py <pdf-directory> to recheck fingerprints and literal
unit matches. This is read-only. Only the optional local PDF pass needs pypdfium2.
"""
import csv
import hashlib
import json
import math
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "data" / "verification"
CHECKS = ROOT / "fulltext_checks.csv"
INVENTORY = ROOT / "fulltext_inventory.csv"

# Each factor converts from the printed unit into the workbook unit.
UNITS = {
    "Rate_Gbps": [(1, r"G(?:b(?:it|ps|/)|bits)"), (.001, r"Mb"), (.000001, r"[Kk]b")],
    "Baud_GBd": [(1, r"G[Bb](?:d|aud)")],
    "Power_mW": [(1, r"mW"), (1000, r"W\b"), (.001, r"[uμ]W")],
    "Energy_pJb": [(1, r"pJ|mW\s*/\s*\(?Gb"), (.001, r"fJ")],
    "Node_nm": [(1, r"nm\b"), (1000, r"[uμ]m\b")],
    "Area_mm2": [(1, r"mm\s*2"), (1e-6, r"[uμ]m\s*2")],
    "BW_GHz": [(1, "GHz")], "Zt_dBOhm": [(1, r"dB\s*(?:Ω|Ohm)")],
    "Sens_dBm": [(1, "dBm")], "ER_dB": [(1, r"dB(?![mΩ])")],
    "THD_pct": [(1, "%")], "Cpd_fF": [(1, "fF"), (1000, "pF")],
    "Resp_AW": [(1, r"A\s*/\s*W")], "GDV_ps": [(1, r"ps")],
    "IRN_pA_rtHz": [(1, "pA")], "IRN_uArms": [(1, "[uμ]A")],
    "Swing_Vppd": [(1, r"V\s*(?:pp|p-p)"), (.001, r"mV\s*pp")],
    "Vout_mVppd": [(1, r"mV\s*pp")], "RLM": [(.01, "%")],
    "Imod_mApp": [(1, r"mA")], "Areal_Gbps_mm2": [(1, r"Gb/s/mm2"), (1000, r"Tb/s/mm2")],
    "Jitter_rms_ps": [(1, r"ps")], "Jitter_pp_ps": [(1, r"ps")], "Pout_dBm": [(1, "dBm")],
}
for group in ("Rate_Gbps Agg_Gbps", "BW_GHz EO_BW_GHz OE_BW_GHz Ch_spacing_GHz",
              "Energy_pJb TX_pJb RX_pJb Tuning_pJb", "Node_nm Wavelength_nm",
              "ER_dB Gain_dB Gain_range_dB TDECQ_dB DR_dB", "Sens_dBm OMA_dBm Overload_dBm",
              "Imod_mApp Ibias_mA Imax_mApp"):
    primary, *others = group.split()
    for key in others:
        UNITS[key] = UNITS[primary]
from schema import AFE_BASE  # noqa: E402  (TRX front-end columns use the TX / RX units)
for key, base in AFE_BASE.items():
    UNITS[key] = UNITS[base]

NUM = re.compile(r"(?<![\d.])(-?\d+(?:\.\d+)?)\s*[-‐‑]?\s*")


def expand(pages):
    out = set()
    for entry in pages.replace(" ", "").split(","):
        a, *b = map(int, entry.split("-"))
        out.update(range(a, (b or [a])[0] + 1))
    return sorted(out)


def tokens(text, pages):
    """Index numbers from the reviewed pages only, excluding reference lists."""
    for n in pages:
        t = unicodedata.normalize("NFKC", text[n-1]).replace("−", "-").replace("–", "-").replace("\xad", "")
        t = re.split(r"\b(?:REFERENCES|R EFERENCES|References)\b", t)[0]
        for m in NUM.finditer(t):
            yield n, float(m[1]), t[m.end():m.end()+22]


def locate(col, value, numbers):
    """Require a signed numeric match and a compatible unit. No inference from unlabelled values."""
    for multiplier, unit in UNITS.get(col, ()):
        hits = {n for n, x, suffix in numbers
                if math.isclose(x * multiplier, value, rel_tol=1e-6)
                and re.match(unit, suffix)}
        if hits:
            return ("found" if multiplier == 1 else "scaled"), sorted(hits)
    return "not found", []


def signature(row):
    """Invalidate cached checks when the source, workbook values or operating point change."""
    import schema
    keys = set().union(*(schema.columns(s) for s in schema.SHEETS)) - {"Evidence", "Affiliation", "Authors"}
    def canonical(v):
        return format(v, ".15g") if isinstance(v, (float, int)) else str(v)
    data = {k: canonical(v) for k, v in row.items() if k in keys and v not in ("", None)}
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def records(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def load_checks():
    if not (CHECKS.exists() and INVENTORY.exists()):
        return {}
    rows = {(r["Sheet"], r["ID"]): r for r in records(INVENTORY) if r["SHA256"]}
    cache = {}
    for c in records(CHECKS):
        key = (c["Sheet"], c["ID"])
        row = rows.get(key)
        if not row or row["SHA256"] != c["SHA256"] or row["RowHash"] != c["RowHash"]:
            continue
        if c["Status"] not in ("found", "scaled", "derived", "manual: ok", "manual: derived", "manual: scaled"):
            continue
        pages = set(map(int, c["Pages"].split()))
        if not pages or not pages.issubset(expand(row["Pages"])):
            continue
        cache.setdefault(key, (row, {}))[1][c["Column"]] = (float(c["Value"]), c["Status"], pages)
    return cache


def checks_for(cache, sheet, row):
    entry = cache.get((sheet, row["ID"]))
    if entry:
        meta, cols = entry
        if (meta["DOI"] == row.get("DOI") and meta["Source"] == row.get("Source")
                and meta["RowHash"] == signature(row)):
            return cols
    return {}


def replay(directory):
    import pypdfium2
    checks = load_checks()
    paths = {hashlib.sha256(path.read_bytes()).hexdigest(): path for path in directory.rglob("*.pdf")}
    count = missing = web = 0
    for meta, cols in checks.values():
        if meta["Access"] == "Public PDF (web text hash)":
            if any(status in ("found", "scaled") for _, status, _ in cols.values()):
                raise ValueError("Web-only decisions require a basis and page citation.")
            web += 1
            continue
        path = paths.get(meta["SHA256"])
        if not path:
            missing += 1
            continue
        with pypdfium2.PdfDocument(path) as doc:
            numbers = list(tokens([p.get_textpage().get_text_bounded() for p in doc], expand(meta["Pages"])))
        for col, (v, status, pp) in cols.items():
            if status in ("found", "scaled"):
                if locate(col, v, numbers) != (status, sorted(pp)):
                    raise ValueError(f"{meta['ID']} {col} differs from original check")
                count += 1
    print(f"Reproduced {count} numeric matches. Missing PDF for {missing} of {len(checks)-web} file-backed rows. "
          f"Separate web-only checks for {web} rows.")
    if missing:
        raise SystemExit(1)


def pdf_inputs(directory):
    """Read PDF files or ZIP members directly, without extracting archives."""
    import zipfile
    limit = 125_000_000
    for path in sorted(directory.rglob("*")):
        if not path.is_file():
            continue
        if path.suffix.lower() == ".pdf" and path.stat().st_size <= limit:
            yield path.name, path.read_bytes()
        elif path.suffix.lower() == ".zip":
            with zipfile.ZipFile(path) as archive:
                for info in archive.infolist():
                    if info.filename.lower().endswith(".pdf") and info.file_size <= limit:
                        yield f"{path.name}/{info.filename}", archive.read(info)


def scan(directory, output):
    """Produce review candidates from locally acquired papers. Never change survey evidence."""
    import pypdfium2
    import schema
    import workbook

    def normalize(s):
        return re.sub("[^a-z0-9]", "", unicodedata.normalize("NFKC", s).lower())

    pending = [(s, r, normalize(r["Title"])) for s in schema.SHEETS for r in workbook.read_sheet(s)
               if r["Evidence"] == "Abstract only"]
    known = {r["SHA256"] for r in records(INVENTORY) if r["SHA256"]}
    fields = ["File", "SHA256", "Sheet", "ID", "DOI", "Match", "PDF_pages", "Number_hits", "Check"]
    seen = set()
    if not directory.is_dir():
        raise ValueError("Select a folder containing PDF or ZIP files.")
    with output.open("x", encoding="utf-8-sig", newline="") as f:
        out = csv.DictWriter(f, fields, lineterminator="\n")
        out.writeheader()
        for name, raw in pdf_inputs(directory):
            digest = hashlib.sha256(raw).hexdigest()
            if digest in seen:
                continue
            seen.add(digest)
            if name.startswith(("=", "+", "-", "@")):
                name = "'" + name
            result = dict(File=name, SHA256=digest)
            if digest in known:
                out.writerow(dict(result, Match="Previously reviewed PDF"))
                continue
            try:
                with pypdfium2.PdfDocument(raw) as doc:
                    text = [p.get_textpage().get_text_bounded() for p in doc]
            except pypdfium2.PdfiumError:
                out.writerow(dict(result, Match="Cannot read PDF"))
                continue
            head = " ".join(text[:2])
            compact = normalize(head)
            doi_text = re.sub(r"\s+", "", head).lower()
            explicit = re.search(r"Digital Object Identifier\s+(10\.\d{4,9}/[\w.-]+)", text[0], re.I) if text else None
            matches = []
            for sheet, row, title in pending:
                by_title = len(title) >= 24 and title in compact
                doi = row["DOI"].lower()
                by_doi = bool(doi and re.search(re.escape(doi) + r"(?!\d)", doi_text))
                if by_title or by_doi:
                    kind = "Title and DOI" if by_title and by_doi else "Title" if by_title else "DOI"
                    if explicit and explicit[1].lower().rstrip(".") != doi:
                        kind = "Conflicting DOI " + explicit[1].rstrip(".")
                    matches.append((sheet, row, kind))
            result["PDF_pages"] = len(text)
            if not matches:
                out.writerow(dict(result, Match="No pending match"))
                continue
            nums = list(tokens(text, range(1, len(text) + 1)))
            for sheet, row, kind in matches:
                if kind.startswith("Conflicting DOI"):
                    out.writerow(dict(result, Sheet=sheet, ID=row["ID"], DOI=row["DOI"], Match=kind))
                    continue
                hits, missing = [], []
                for col in schema.columns(sheet):
                    v = row[col]
                    if col in ("Year", "Lanes", "WDM_ch") or not isinstance(v, (int, float)):
                        continue
                    _, pages = locate(col, v, nums)
                    if pages:
                        hits.append(col + " pp. " + ",".join(map(str, pages)))
                    else:
                        missing.append(col)
                out.writerow(dict(result, Sheet=sheet, ID=row["ID"], DOI=row["DOI"], Match=kind,
                                  Number_hits=" | ".join(hits), Check=" ".join(missing)))
    print(f"Scanned {len(seen)} unique files against {len(pending)} pending rows. Review candidates in {output}.")


if __name__ == "__main__":
    import argparse
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("directory", type=Path)
    cli.add_argument("--scan", type=Path, metavar="NEW_CSV", help="Screen PDF/ZIP files against pending workbook rows")
    args = cli.parse_args()
    if args.scan:
        scan(args.directory, args.scan)
    else:
        replay(args.directory)
