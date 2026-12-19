"""Second-pass check of full-text values: is every number in a row present in its source pages?

    python scripts/crosscheck.py                 # all "Full text (auto)" rows -> data/verification/crosscheck.csv
    python scripts/crosscheck.py --ids ISSCC2026_23.1 JSSC2025_Qi
    python scripts/crosscheck.py --since 2024    # only rows from 2024 on
    python scripts/crosscheck.py --promote       # also set Evidence of fully located rows to "Full text (cross-checked)"

For each numeric value the checker looks for the same number in the paper text (the pages named in
Source for ISSCC, the whole paper for JSSC), allowing for unit scaling (W/mW/uW, pJ/fJ, Gb/s/Mb/s,
kOhm vs dBOhm, um vs nm, um2 vs mm2) and for minus signs lost in old PDFs.  A value can also be
"derived" when it follows from other values of the row (Energy = Power / Rate, Agg = Lanes x Rate).
For a baud rate explicitly marked as derived in Notes, recompute it from the selected mode before
matching page text. A matching number in the paper may be a bit rate for a different mode.

External papers use fulltext_inventory.csv and fulltext_checks.csv when the source,
DOI, file digest and row signature agree. See fulltext.py for the local PDF pass.

Values the checker cannot locate are reviewed by hand and recorded in data/verification/manual_checks.csv
(Verdict: ok = in the paper in another form, derived = computed from reported numbers, same-chip = from the
ISSCC/JSSC twin, convention = survey convention e.g. coherent rate per tributary); they then show "manual: ...".

Status per value:   found (number + unit) | scaled (other unit prefix) | sign-lost? (|value| found, minus
                    sign lost in the PDF text) | derived | weak (number present without its unit) | not found
The report holds page numbers only, never text from the papers (the papers' copyright stays with
the publishers and the local databases must not be uploaded anywhere).

Needs the local ISSCC_PAPERDB / JSSC_PAPERDB databases (see scripts/paperdb.py).
"""
from __future__ import annotations

import argparse
import csv
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paperdb as P  # noqa: E402
import schema as S  # noqa: E402
import workbook as W  # noqa: E402
import fulltext as F  # noqa: E402

OUT = W.REPO / "data" / "verification" / "crosscheck.csv"
MANUAL = W.REPO / "data" / "verification" / "manual_checks.csv"   # curator decisions on values the checker cannot find
SKIP = {"Year", "Lanes", "WDM_ch"}
# extra scale factors to try, value_in_sheet = number_in_text * factor
SCALES = {
    "Power_mW": (1e3, 1e-3), "Energy_pJb": (1e-3, 1e3), "TX_pJb": (1e-3, 1e3), "RX_pJb": (1e-3, 1e3),
    "Rate_Gbps": (1e3, 1e-3), "Agg_Gbps": (1e3, 1e-3), "Node_nm": (1e3,), "Area_mm2": (1e-6, 1e-2),
    "Cpd_fF": (1e3,), "IRN_uArms": (1e-3, 1e3), "IRN_pA_rtHz": (1e3,), "BW_GHz": (1e-3, 1e3),
    "Swing_Vppd": (1e-3,), "Wavelength_nm": (1e3,),
}
NUM = re.compile(r"(?<![\d.])(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?|\.\d+)")


# unit that must follow the number for a strong match (old PDFs lose u/Ohm glyphs, hence the loose forms)
UNIT = {
    "Power_mW": r"(m|u|µ|μ|k)?W(?![a-z])", "Energy_pJb": r"([pfn]J|mW\s*/\s*\(?\s*Gb)", "TX_pJb": r"([pfn]J|mW\s*/\s*\(?\s*Gb)",
    "RX_pJb": r"([pfn]J|mW\s*/\s*\(?\s*Gb)",
    "Rate_Gbps": r"[GMT](b|B|baud|bps|bit)", "Agg_Gbps": r"[GMT](b|B|bps|bit)", "BW_GHz": r"[GMk]Hz",
    "Zt_dBOhm": r"(dB|k?\u03a9|k?\u2126|k?Ohm|k\b)", "Sens_dBm": r"dBm", "OMA_dBm": r"dBm", "ER_dB": r"dB",
    "TDECQ_dB": r"dB", "Area_mm2": r"(mm|um|µm|μm|m2|m\b)", "Node_nm": r"(-?\s*nm|-?\s*(u|µ|μ)?m\b)",
    "Wavelength_nm": r"(-?\s*nm|-?\s*(u|µ|μ)m\b)", "Swing_Vppd": r"m?V", "Cpd_fF": r"[fp]F",
    "IRN_uArms": r"(u|µ|μ|n|p)?A", "IRN_pA_rtHz": r"pA",
}


def _numbers(text):
    """{value: [(page, following_text), ...]} for every number in the text, plus products 'a x b' (areas)."""
    out = defaultdict(list)
    for page, t in text:
        t = t.replace("\u2009", "").replace("\u202f", "").replace("\u00a0", " ")
        for m in NUM.finditer(t):
            try:
                out[float(m.group(1).replace(",", ""))].append((page, t[m.end():m.end() + 10]))
            except ValueError:
                pass
        for m in re.finditer(r"(\d+(?:\.\d+)?)\s*[x\u00d7*]\s*(\d+(?:\.\d+)?)", t):
            out[round(float(m.group(1)) * float(m.group(2)), 9)].append((page, t[m.end():m.end() + 10]))
    return out


def _close(a, b, tol=0.006):
    return a == b or (b != 0 and abs(a - b) / abs(b) <= tol)


def _match(col, v, nums):
    """Return (status, pages) for one value: found / weak (number present, unit missing) / scaled / sign-lost."""
    col = S.AFE_BASE.get(col, col)    # TRX front-end columns match like their TX / RX counterparts
    unit = re.compile(r"^\s*[-\u2010\u2011]?\s*(" + UNIT.get(col, r"\S") + ")")   # "3.5-pJ/bit", "35-GHz"

    def find(target, tol=0.006):
        strong, weak = set(), set()
        for n, hits in nums.items():
            if _close(n, target, tol):
                for pg, after in hits:
                    (strong if unit.match(after) else weak).add(pg)
        return strong, weak
    strong, weak = find(abs(v))
    neg = v < 0 and col in ("Sens_dBm", "OMA_dBm")
    if strong:
        return ("sign-lost?" if neg else "found"), strong
    if col == "Zt_dBOhm":       # gain given in Ohm or kOhm in the text
        for n, hits in nums.items():
            for f in (1.0, 1e3):
                if n > 0 and abs(20 * math.log10(n * f) - v) <= 0.25:
                    pg = {p for p, after in hits if re.match(r"^\s*(k?\u03a9|k?\u2126|k?Ohm|k\b|\s*$)", after)}
                    if pg:
                        return "scaled", pg
    if col in ("OMA_dBm", "Sens_dBm"):     # optical power given in mW or uW in the text
        for n, hits in nums.items():
            for f, u in ((1.0, r"mW"), (1e-3, r"(u|µ|μ)W")):
                if n > 0 and abs(10 * math.log10(n * f) - v) <= 0.06:
                    pg = {p for p, after in hits if re.match(r"^\s*-?\s*" + u, after)}
                    if pg:
                        return "scaled", pg
    for f in SCALES.get(col, ()):
        st, _ = find(abs(v) / f, 0.01)
        if st:
            return "scaled", st
    if weak:
        return "weak", weak
    return "not found", set()


def _derived(col, v, r):
    def n(k):
        x = r.get(k)
        return x if isinstance(x, (int, float)) and not isinstance(x, bool) else None
    p, rate, lanes, agg, e = n("Power_mW"), n("Rate_Gbps"), n("Lanes"), n("Agg_Gbps"), n("Energy_pJb")
    tx, rx = n("TX_pJb"), n("RX_pJb")
    cands = []
    if col == "Energy_pJb" and p and rate:
        cands += [p / rate] + ([p / rate / lanes] if lanes else []) + ([p / agg] if agg else [])
    if col == "Energy_pJb" and tx and rx:
        cands.append(tx + rx)
    if col == "Power_mW" and e and rate:
        cands += [e * rate] + ([e * rate * lanes] if lanes else []) + ([e * agg] if agg else [])
    if col == "Agg_Gbps" and rate and lanes:
        cands.append(rate * lanes)
    return any(_close(v, c, 0.03) for c in cands if c)


def _baud_status(r):
    """Return None for direct readings. Check derived rates at the indicated lane/tributary scope."""
    mark = re.search(r"Derived baud rate \(([^)]+)\)", str(r.get("Notes", "")))
    if not mark:
        return None
    mode = mark.group(1)
    factors = {
        "NRZ": 1, "NRZ mode": 1, "PAM2": 1, "OOK": 1, "BPSK": 1,
        "PAM4": 2, "Optical PAM4": 2, "QPSK": 2, "QPSK receiver": 2,
        "QPSK per I/Q tributary": 1, "16QAM per I/Q tributary": 2,
        "Single-polarization 16QAM": 4, "16QAM receiver": 4,
    }
    rate, baud = r.get("Rate_Gbps"), r.get("Baud_GBd")
    modes = str(r.get("Modulation", "")).split("/")
    if (mode in factors and any(m in mode.split() for m in modes)
            and isinstance(rate, (float, int)) and isinstance(baud, (float, int))
            and rate > 0 and math.isclose(rate / factors[mode], baud, abs_tol=1e-9)):
        return "derived"
    return "not found"


def _source_text(r, cache):
    src = str(r.get("Source", ""))
    m = re.match(r"(ISSCC|JSSC)_PAPERDB:(.+?\.pdf)(?:\s+p\.(\d+)(?:-(\d+))?)?\s*$", src)
    if not m:
        return None
    db = P.ISSCC_DB if m.group(1) == "ISSCC" else P.JSSC_DB
    key = (m.group(1), m.group(2), m.group(3), m.group(4))
    if key in cache:
        return cache[key]
    con = P.connect(db)
    doc = con.execute("select doc_id from documents where rel_path=? order by dup_of is not null limit 1",
                      (m.group(2),)).fetchone()
    if doc is None:
        cache[key] = None
        return None
    if m.group(3):
        a = int(m.group(3))
        b = int(m.group(4) or a)
        rows = con.execute("select page_num, text from pages where doc_id=? and page_num between ? and ? "
                           "order by page_num", (doc[0], a, b + 1)).fetchall()   # +1: figure/table page
    else:
        rows = con.execute("select page_num, text from pages where doc_id=? order by page_num", (doc[0],)).fetchall()
    con.close()
    cache[key] = [(int(p), t or "") for p, t in rows]
    return cache[key]


def load_manual():
    """{(sheet, ID, column): (value, verdict, note)} from manual_checks.csv."""
    out = {}
    if MANUAL.exists():
        with MANUAL.open(encoding="utf-8-sig") as f:
            for m in csv.DictReader(f):
                try:
                    val = float(m["Value"])
                except ValueError:
                    continue
                out[(m["Sheet"], m["ID"], m["Column"])] = (val, m["Verdict"], m.get("Note", ""))
    return out


def check_rows(rows_by_sheet, ids=None, since=None):
    cache, report = {}, []
    manual = load_manual()
    external = F.load_checks()
    for sheet, rows in rows_by_sheet.items():
        for r in rows:
            if r.get("Evidence") not in ("Full text (auto)", "Full text (cross-checked)"):
                continue
            if ids and r["ID"] not in ids:
                continue
            if since and int(r.get("Year") or 0) < since:
                continue
            text = _source_text(r, cache)
            nums = _numbers(text) if text else {}
            checked = F.checks_for(external, sheet, r) if text is None else {}
            for col in S.columns(sheet):
                v = r.get(col)
                if col in SKIP or col not in S.NUMERIC[sheet] or not isinstance(v, (int, float)) or isinstance(v, bool):
                    continue
                baud_status = _baud_status(r) if col == "Baud_GBd" else None
                if baud_status:
                    st, pg = baud_status, set()
                    if col in checked and st == "derived" and checked[col][0] == v:
                        pg = checked[col][2]
                elif col in checked and checked[col][0] == v:
                    _, st, pg = checked[col]
                elif text is None:
                    st, pg = "no source", set()
                else:
                    st, pg = _match(col, float(v), nums)
                    if st == "not found" and _derived(col, float(v), r):
                        st = "derived"
                if not baud_status and st in ("not found", "weak", "no source"):
                    mv = manual.get((sheet, r["ID"], col))
                    if mv and _close(float(v), mv[0], 1e-6):
                        st = f"manual: {mv[1]}"
                report.append(dict(Sheet=sheet, ID=r["ID"], Year=r.get("Year"), Column=col, Value=v, Status=st,
                                   Pages=" ".join(str(p) for p in sorted(pg)[:6])))
    return report


def summarize(report):
    per = defaultdict(Counter)
    for x in report:
        per[(x["Sheet"], x["ID"])][x["Status"]] += 1
    clean = [k for k, c in per.items() if not (c["not found"] or c["no source"] or c["weak"])]
    return per, clean


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ids", nargs="*")
    ap.add_argument("--since", type=int)
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--promote", action="store_true",
                    help='set Evidence = "Full text (cross-checked)" on "Full text (auto)" rows whose values were all located')
    a = ap.parse_args(argv)
    data = {s: W.read_sheet(s) for s in W.DATA_SHEETS}
    rep = check_rows(data, set(a.ids) if a.ids else None, a.since)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["Sheet", "ID", "Year", "Column", "Value", "Status", "Pages"], lineterminator="\n")
        w.writeheader()
        w.writerows(rep)
    per, clean = summarize(rep)
    print(Counter(x["Status"] for x in rep))
    print(f"{len(per)} rows checked, {len(clean)} with every value located; report -> {out}")
    if a.promote:
        ev = {(s, r["ID"]): r.get("Evidence") for s, rows in data.items() for r in rows}
        up = defaultdict(list)
        for s, rid in clean:
            if ev.get((s, rid)) == "Full text (auto)":
                up[s].append((rid, {"Evidence": "Full text (cross-checked)"}))
        n = sum(len(v) for v in up.values())
        if n:
            W.apply_updates(dict(up))
        print(f"promoted {n} rows to Full text (cross-checked)")
    for (s, rid), c in sorted(per.items(), key=lambda kv: kv[0][1]):
        if c["not found"] or c["no source"] or c["weak"]:
            miss = [f"{x['Column']}={x['Value']}" + ("?" if x["Status"] == "weak" else "") for x in rep
                    if x["ID"] == rid and x["Sheet"] == s and x["Status"] in ("not found", "no source", "weak")]
            print(f"  {s}:{rid}: " + ", ".join(miss))


if __name__ == "__main__":
    main()
