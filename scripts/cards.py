"""Print compact "paper cards" (the measurement evidence) for curation.

    python scripts/cards.py ISSCC:2024:18.2 JSSC:10.1109/JSSC.2022.3218558 ...
    python scripts/cards.py --batch RX --year 2023 [--venue JSSC]

ISSCC card: title, authors, and every body sentence that carries a number with
an optical-link unit (ISSCC comparison tables are images, so the body is the
only text evidence).  JSSC card: title, abstract, the comparison-table page
around "This work", and the conclusion.
"""
import argparse
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paperdb as P  # noqa: E402

UNIT = re.compile(
    r"(Gb/s|Gbps|GBd|Gbaud|GS/s|[pf]J/b|pJ/bit|mW|\bW\b|dBm|dB\s*Ω|dBΩ|dBohm|kΩ|\bΩ\b|GHz|MHz|pA/|μA|µA|uA|"
    r"Vpp|Vppd|mVpp|\bER\b|extinction|OMA|TDECQ|BER|SER|mm2|mm²|μm2|fF|\bnm\b|\bkm\b|\bdB\b|sensitiv|"
    r"bandwidth|noise|power|efficien)", re.I)
NUMUNIT = re.compile(
    r"(?<![Fig.\s])\d[\d.,]*\s?(?:×\s?\d+\s?)?(Gb/s|Gbps|GBd|Gbaud|GS/s|[pf]J/b|pJ/bit|[mµμu]W|W\b|dBm|dB\s?Ω|dBΩ|dBohm|"
    r"[kK]Ω|Ω|[GM]Hz|pA/|[μµu]A|m?Vpp|Vppd|V\b|dB\b|mm2|mm²|[μµu]m2|fF|nm\b|km\b|m\b|ps|%)|"
    r"10\s?[-−–]\s?\d+|\de-\d+", re.I)


def sentences(text: str):
    text = P._clean(text)
    return re.split(r"(?<=[.;])\s+(?=[A-Z(\[])", text)


def isscc_card(p, limit=3600):
    body = P._clean(p["text"])
    k = body.find(p["authors"][:25]) if p["authors"] else -1
    if 0 < k < 1500:
        body = body[k + len(p["authors"]):]
    body = re.sub(r"References:.*$", "", body)
    sents = [re.sub(r"\(?Figs?\.\s*\d+\.\d+\.\d+\)?", "", s) for s in sentences(body)]
    keep = [s for s in sents if NUMUNIT.search(s)]
    out, n = [], 0
    for s in reversed(keep):          # results live at the end of an ISSCC paper
        if n + len(s) > limit:
            break
        out.append(s)
        n += len(s) + 1
    return " ".join(reversed(out))


_TAB = re.compile(r"TABLE\s+[IVX]+\s*[A-Z ,\-–/]{0,80}?(COMPARISON|SUMMARY|PERFORMANCE|STATE|BENCHMARK)")


def _table_excerpt(pages, width=1800):
    """Text of the comparison / performance-summary table(s), last one first."""
    found = []
    for t in pages:
        tt = P._clean(t)
        for m in _TAB.finditer(tt):
            found.append(tt[m.start(): m.start() + width])
    if found:
        return " ||| ".join(reversed(found))[: int(width * 1.6)]
    return ""


def _conclusion(pages, width=1500):
    full = P._clean(" ".join(pages))
    m = re.search(r"\b(?:[IVX]+\.\s*)?C\s?ONCLUSION", full)
    if not m:
        return ""
    txt = full[m.end(): m.end() + width]
    return re.split(r"ACKNOWLEDG|REFERENCES", txt)[0]


JSSC_SIZES = {"abstract": 1200, "table": 500, "conclusion": 900}


def jssc_card(rec):
    pages = rec["page_texts"]
    n = JSSC_SIZES
    return {"abstract": rec["abstract"][:n["abstract"]] or P._clean(pages[0])[:n["abstract"]],
            "table": _table_excerpt(pages)[:n["table"]], "conclusion": _conclusion(pages)[:n["conclusion"]]}


def load_screen():
    return list(csv.DictReader((P.REPO / "data" / "screening_fulltext.csv").open(encoding="utf-8-sig")))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("keys", nargs="*")
    ap.add_argument("--batch", help="TX, RX or TRX: all included papers of that category")
    ap.add_argument("--year", type=int, nargs="*")
    ap.add_argument("--venue")
    ap.add_argument("--limit", type=int, default=3600)
    ap.add_argument("--compact", action="store_true", help="shorter JSSC excerpts")
    a = ap.parse_args()
    if a.compact:
        JSSC_SIZES.update(abstract=1000, table=0, conclusion=650)

    want_isscc, want_jssc = set(), set()
    for k in a.keys:
        v, rest = k.split(":", 1)
        if v == "ISSCC":
            y, pn = rest.split(":")
            want_isscc.add((int(y), pn))
        else:
            want_jssc.add(rest.lower())
    if a.batch:
        for r in load_screen():
            if r["decision"] != "include" or a.batch not in r["category"].split(";"):
                continue
            if a.year and int(r["year"]) not in a.year:
                continue
            if a.venue and r["venue"] != a.venue:
                continue
            if r["venue"] == "ISSCC":
                want_isscc.add((int(r["year"]), r["paper_no"]))
            else:
                want_jssc.add(r["rel_path"].lower())

    if want_isscc:
        for p in P.iter_isscc_papers():
            if (p["year"], p["paper_no"]) in want_isscc:
                print(f"\n##### ISSCC {p['year']} {p['paper_no']} | {p['title']}\n# {p['authors'][:160]}\n"
                      f"# src: {p['rel_path']} p.{p['pages'][0]}\n{isscc_card(p, a.limit)}")
    if want_jssc:
        for rec in P.iter_jssc_papers(with_text=True):
            if rec["doi"].lower() in want_jssc or rec["rel_path"].lower() in want_jssc:
                c = jssc_card(rec)
                print(f"\n##### JSSC {rec['year']} | {rec['title']}\n# {rec['authors'][:120]} | doi {rec['doi']}\n"
                      f"# src: {rec['rel_path']} ({rec['page_count']} p)\n[ABS] {c['abstract']}\n"
                      f"[TABLE] {c['table']}\n[CONCL] {c['conclusion']}")


if __name__ == "__main__":
    main()
