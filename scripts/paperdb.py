"""Read-only access to the local ISSCC / JSSC full-text PaperDB packages.

The two PaperDB folders sit next to this repository by default:

    <parent>/ISSCC_PAPERDB/.paperdb/papers.db
    <parent>/JSSC_PAPERDB/.paperdb/papers.db

Override with the environment variables ISSCC_PAPERDB / JSSC_PAPERDB (package
root folders).  Nothing here writes to the databases.

ISSCC is stored as session PDFs, so ``iter_isscc_papers`` splits sessions into
individual papers using the running header ``ISSCC YYYY / SESSION N / ... / N.M``
and de-duplicates by (year, paper number).  Note that ISSCC digest figure pages
are images: comparison tables are NOT in the extracted text, only captions.
JSSC documents are already one paper each; their tables are usually text.
"""
from __future__ import annotations

import os
import re
import sqlite3
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PARENT = REPO.parent


def _db(env: str, folder: str) -> Path:
    root = Path(os.environ.get(env, PARENT / folder))
    return root / ".paperdb" / "papers.db"


ISSCC_DB = _db("ISSCC_PAPERDB", "ISSCC_PAPERDB")
JSSC_DB = _db("JSSC_PAPERDB", "JSSC_PAPERDB")


def connect(path: Path) -> sqlite3.Connection:
    con = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    return con


# --------------------------------------------------------------------------- ISSCC
_HDR = re.compile(r"ISSCC\s+(\d{4})\s*/\s*SESSION\s+(\d+)\s*/\s*(.*?)\s*/\s*(\d+\.\d+)\b")
_FIG = re.compile(r"Figure\s+(\d+\.\d+)\.\d+\s*:")


def _clean(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("ﬁ", "fi").replace("ﬂ", "fl").replace("ﬀ", "ff")).strip()


def _isscc_title(text: str, pno: str) -> tuple[str, str]:
    """Return (title, authors_block) from the first text page of a paper."""
    raw = text.split("\n")
    lines = [ln.strip() for ln in raw]
    a, b = pno.split(".")
    num = re.compile(rf"^{a}\s*\.\s*{b}(\s+|$)")
    start = None
    for i, ln in enumerate(lines):
        if num.match(ln) and "SESSION" not in ln:
            start = i
            break
    if start is None:
        return "", ""
    first = num.sub("", lines[start]).strip()
    j = start + 1
    title_lines = []
    if first:
        title_lines.append(first)
        cont = raw[start].endswith((" ", "-", "‐"))
    else:  # old format: number on its own line
        cont = True
    while cont and j < len(lines) and lines[j] and len(title_lines) < 7:
        title_lines.append(lines[j])
        cont = raw[j].endswith((" ", "-", "‐", "\t"))
        j += 1
    while j < len(lines) and not lines[j]:
        j += 1
    auth = []
    while j < len(lines) and lines[j] and len(auth) < 2:
        auth.append(lines[j])
        j += 1
    title = _clean(" ".join(title_lines)).replace("- ", "-")
    return title, _clean(" ".join(auth))


def iter_isscc_papers(db: Path = ISSCC_DB):
    """Yield one dict per ISSCC paper: venue, year, paper_no, session, title,
    authors, text (body), fig_text (captions), rel_path, pages."""
    con = connect(db)
    docs = con.execute(
        "select doc_id, rel_path, year, kind from documents where dup_of is null "
        "and kind in ('digest','session','other','paper') order by year, rel_path"
    ).fetchall()
    seen: dict[tuple[int, str], dict] = {}
    for d in docs:
        pages = con.execute(
            "select page_num, text from pages where doc_id=? order by page_num", (d["doc_id"],)
        ).fetchall()
        cur = None
        for p in pages:
            t = p["text"] or ""
            m = _HDR.search(t[:600])
            if m and len(t) > 3000:
                year, sess, sname, pno = int(m.group(1)), int(m.group(2)), _clean(m.group(3)), m.group(4)
                if sname.upper() in ("OVERVIEW",):
                    cur = None
                    continue
                key = (year, pno)
                if key in seen:  # duplicate copy of the same paper in another container
                    cur = None
                    continue
                title, authors = _isscc_title(t, pno)
                cur = dict(venue="ISSCC", year=year, paper_no=pno, session=f"{sess} {sname}",
                           title=title, authors=authors, text=t, fig_text="",
                           rel_path=d["rel_path"], pages=[p["page_num"]], doi="")
                seen[key] = cur
            elif cur is not None:
                figs = set(_FIG.findall(t))
                if figs and figs <= {cur["paper_no"]}:
                    cur["fig_text"] += "\n" + t
                    cur["pages"].append(p["page_num"])
                elif figs:
                    cur = None
    con.close()
    return sorted(seen.values(), key=lambda r: (r["year"], [int(x) for x in r["paper_no"].split(".")]))


# --------------------------------------------------------------------------- JSSC
def iter_jssc_papers(db: Path = JSSC_DB, with_text: bool = True):
    con = connect(db)
    docs = con.execute(
        "select doc_id, rel_path, year, title, authors, abstract, doi, page_count from documents "
        "where dup_of is null and page_count >= 3 order by year, rel_path"
    ).fetchall()
    for d in docs:
        rec = dict(venue="JSSC", year=d["year"], paper_no="", session="", title=_clean(d["title"] or ""),
                   authors=_clean(d["authors"] or ""), abstract=_clean(d["abstract"] or ""),
                   doi=(d["doi"] or "").strip(), rel_path=d["rel_path"], doc_id=d["doc_id"],
                   page_count=d["page_count"])
        if with_text:
            rec["page_texts"] = [r[0] or "" for r in con.execute(
                "select text from pages where doc_id=? order by page_num", (d["doc_id"],))]
            rec["text"] = "\n".join(rec["page_texts"])
        yield rec
    con.close()


def jssc_pages(doc_id: int, db: Path = JSSC_DB) -> list[str]:
    con = connect(db)
    out = [r[0] or "" for r in con.execute("select text from pages where doc_id=? order by page_num", (doc_id,))]
    con.close()
    return out


# --------------------------------------------------------------------------- scoring
OPTICAL_TERMS = [
    r"optical", r"photo-?diode", r"photo-?detector", r"transimpedance", r"\bTIAs?\b", r"VCSEL", r"laser",
    r"\bMZMs?\b", r"Mach[-– ]Zehnder", r"micro-?ring", r"ring[- ]resonator", r"ring modulator", r"\bMRMs?\b",
    r"silicon[- ]photonic", r"\bSiPh\b", r"photonic", r"\bfib(er|re)\b", r"\bOMA\b", r"extinction ratio",
    r"TDECQ", r"\bAPDs?\b", r"avalanche", r"\bEAMs?\b", r"electro-?absorption", r"\bWDM\b", r"co-packaged",
    r"modulator driver", r"fib(?:er|re)[- ]?optic", r"\bDML\b", r"\bEML\b",
    r"visible[- ]light", r"\bVLC\b", r"free[- ]space optic", r"\bLi-?Fi\b", r"\bPON\b", r"burst[- ]mode",
]
NEGATIVE_TERMS = [r"LiDAR", r"image sensor", r"pixel", r"time-of-flight", r"\bToF\b", r"fluoresc", r"optogenetic",
                  r"photoplethysmo", r"\bPPG\b", r"\bSPAD\b", r"retina", r"display", r"camera"]
_OPT = [re.compile(t, re.I) for t in OPTICAL_TERMS]
_NEG = [re.compile(t, re.I) for t in NEGATIVE_TERMS]


def optical_score(title: str, body: str) -> tuple[int, int, int]:
    """(title_hits, body_hits, negative_hits)."""
    th = sum(len(p.findall(title)) for p in _OPT)
    bh = sum(len(p.findall(body)) for p in _OPT)
    nh = sum(len(p.findall(title + " " + body)) for p in _NEG)
    return th, bh, nh
