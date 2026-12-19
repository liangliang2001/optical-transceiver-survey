"""Screen every ISSCC / JSSC paper in the local PaperDBs for optical-link content.

Writes data/screening_fulltext.csv: one row per paper whose title or body hits
optical keywords, with hit counts, so a human (or the curator) can decide
include / exclude and the category (TX, RX, TRX).

    python scripts/discover.py
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paperdb as P  # noqa: E402

OUT = P.REPO / "data" / "screening_fulltext.csv"

TITLE_MIN = 1      # any optical word in the title
BODY_MIN = 12      # or many optical words in the body


def main():
    rows = []
    for p in P.iter_isscc_papers():
        body = p["text"] + p["fig_text"]
        th, bh, nh = P.optical_score(p["title"], body)
        if th >= TITLE_MIN or bh >= BODY_MIN:
            rows.append(dict(venue="ISSCC", year=p["year"], paper_no=p["paper_no"], doi="", title=p["title"],
                             session=p["session"], title_hits=th, body_hits=bh, negative_hits=nh,
                             rel_path=p["rel_path"], pages=" ".join(map(str, p["pages"]))))
    for p in P.iter_jssc_papers(with_text=True):
        th, bh, nh = P.optical_score(p["title"], p["text"])
        if th >= TITLE_MIN or bh >= BODY_MIN * 3:
            rows.append(dict(venue="JSSC", year=p["year"], paper_no="", doi=p["doi"], title=p["title"],
                             session="", title_hits=th, body_hits=bh, negative_hits=nh,
                             rel_path=p["rel_path"], pages=f"1-{p['page_count']}"))
    rows.sort(key=lambda r: (-r["year"], r["venue"], r["paper_no"], r["title"]))
    with OUT.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} screened candidates -> {OUT.relative_to(P.REPO)}")


if __name__ == "__main__":
    main()
