"""Papers whose full-text PDF is not on this computer, grouped by publisher and venue, for downloading.

python scripts/needs_fulltext.py [--pdf-dir DIR_OR_GLOB ...]   (after scripts/build.py, which writes the survey CSVs)

Two parts:
  1. Abstract only: rows that still rest on the abstract.
  2. No local PDF: rows read in full from the ISSCC/JSSC text databases or from a web copy, whose PDF is not stored
     locally. The text databases hold no figure or table images, so these PDFs let table values be checked.

Local PDFs are searched in Full_Papers/ and .codex-work/ next to the repository, plus any --pdf-dir folder
(searched recursively) or glob pattern such as "D:/refs/*.pdf". Extra folders are remembered in the git-ignored
cache data/candidates/.cache/local_pdfs.json, together with each file's digest, page-1 DOI and title area.
A PDF belongs to a paper when its digest is the one in fulltext_inventory.csv, when its page-1 DOI is the
paper's DOI, when the paper's title is at the head of page 1, or when the file sits in a folder named after the
venue and its name holds the title (page 1 may print only a cited paper's DOI). A PDF already assigned in the inventory to a
paper with another DOI (for example the conference version of a journal paper) never counts.
Papers with Access "No access" in the inventory cannot be obtained; they keep their abstract-level rows and are
left out of the list.

Writes data/verification/needs_full_text.csv (one row per paper) and needs_full_text.md. The Markdown file
gives the DOIs per venue and, for IEEE Xplore, ready-made Command Search queries of ten DOIs each, the size of
one bulk PDF download. Downloaded PDFs or IEEE ZIP files can go into one folder for
python scripts/fulltext.py <folder> --scan out.csv
"""
import argparse
import csv
import glob
import hashlib
import json
import re
import unicodedata
import zipfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "verification"
CACHE = ROOT / "data" / "candidates" / ".cache" / "local_pdfs.json"
DEFAULT_DIRS = [ROOT.parent / "Full_Papers", ROOT.parent / ".codex-work"]
SHEETS = {"TX": "transmitter_survey", "RX": "receiver_survey", "TRX": "transceiver_survey"}
VENUE_NAME = {
    "JLT": "Journal of Lightwave Technology", "PTL": "IEEE Photonics Technology Letters",
    "TCAS-I": "IEEE Transactions on Circuits and Systems I: Regular Papers",
    "TCAS-II": "IEEE Transactions on Circuits and Systems II: Express Briefs",
    "TMTT": "IEEE Transactions on Microwave Theory and Techniques", "SSCL": "IEEE Solid-State Circuits Letters",
    "MWTL": "IEEE Microwave and Wireless Technology Letters", "OJSSCS": "IEEE Open Journal of the Solid-State Circuits Society",
    "JSSC": "IEEE Journal of Solid-State Circuits", "ISSCC": "IEEE International Solid-State Circuits Conference",
    "VLSI": "Symposium on VLSI Technology and Circuits", "CICC": "IEEE Custom Integrated Circuits Conference",
    "ESSCIRC": "European Solid-State Circuits Conference", "A-SSCC": "IEEE Asian Solid-State Circuits Conference",
    "RFIC": "IEEE Radio Frequency Integrated Circuits Symposium", "IEDM": "IEEE International Electron Devices Meeting",
    "BCICTS": "IEEE BiCMOS and Compound Semiconductor Integrated Circuits and Technology Symposium",
    "OFC": "Optical Fiber Communication Conference", "ECOC": "European Conference on Optical Communication",
}
BATCH = 10  # IEEE Xplore downloads at most ten PDFs at a time
HEAD = 1500  # normalized characters of page 1 in which a title counts as the paper's own title
PARTS = [("Abstract only", "abstract only", "rows that still rest on the abstract; these PDFs add data"),
         ("No local PDF", "no local PDF", "rows read in full from the ISSCC/JSSC text databases or a web copy, "
          "with no PDF on this computer; these PDFs let figure and table values be checked")]
DOI_ON_PAGE = re.compile(r"(?:Digital Object Identifier|DOI)\s*:?\s*(10\.\d{4,9}/\S+)|doi\.org/(10\.\d{4,9}/\S+)", re.I)
NO_ACCESS = "No access"  # inventory Access value of papers that cannot be obtained
NOT_A_PDF = ("Public PDF (web", "Slides")  # inventory Access values whose digest is not the paper's PDF


def normalize(s):
    return re.sub("[^a-z0-9]", "", unicodedata.normalize("NFKC", s or "").lower())


def publisher(doi):
    d = doi.lower()
    if d.startswith(("10.1109/", "10.23919/")):
        return "IEEE Xplore"
    if d.startswith("10.1364/"):
        return "Optica Publishing Group"
    if d.startswith("10.1049/"):
        return "IET Digital Library"
    return "Other" if doi else "No DOI"


def pdf_files(entry):
    """Readers for the PDFs (and PDFs inside ZIP files) of a folder, searched recursively, or of a glob pattern."""
    p = Path(entry)
    paths = sorted(p.rglob("*")) if p.is_dir() else sorted(Path(x) for x in glob.glob(entry))
    for path in paths:
        if not path.is_file() or path.stat().st_size > 125_000_000:
            continue
        if path.suffix.lower() == ".pdf":
            yield path, path.read_bytes
        elif path.suffix.lower() == ".zip":
            with zipfile.ZipFile(path) as archive:
                names = [i.filename for i in archive.infolist()
                         if i.filename.lower().endswith(".pdf") and i.file_size <= 125_000_000]
            for name in names:
                yield path.parent / Path(name).name, lambda a=path, n=name: zipfile.ZipFile(a).read(n)


def local_index(extra):
    """Digest -> {doi, head, folder, file} for every local PDF. Page text needs pypdfium2; digests alone do not."""
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    dirs = list(dict.fromkeys(cache.get("dirs", []) + [str(e) for e in extra]))
    known = cache.get("files", {})
    try:
        import pypdfium2
    except ImportError:
        pypdfium2 = None
        print("pypdfium2 is not installed: matching local PDFs by inventory digest only.")
    found = {}
    for entry in [str(d) for d in DEFAULT_DIRS if d.is_dir()] + dirs:
        for path, read in pdf_files(entry):
            raw = read()
            sha = hashlib.sha256(raw).hexdigest()
            if sha in found:
                continue
            info = known.get(sha)
            if info is None or (pypdfium2 and info.get("head") is None):
                info = {"doi": "", "head": None}
                if pypdfium2:
                    try:
                        with pypdfium2.PdfDocument(raw) as doc:
                            pages = [doc[i].get_textpage().get_text_bounded() for i in range(min(2, len(doc)))]
                    except pypdfium2.PdfiumError:
                        pages = []
                    text = pages[0] if pages else ""
                    if len(normalize(text)) < 300 and len(pages) > 1:  # cover or image-only first page
                        text += " " + pages[1]
                    m = DOI_ON_PAGE.search(text)
                    info = {"doi": (m[1] or m[2]).rstrip(".,;)").lower() if m else "", "head": normalize(text)[:HEAD]}
            found[sha] = {**info, "folder": normalize(path.parent.name), "file": normalize(path.stem)}
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps({"dirs": dirs, "files": found}, indent=0), encoding="utf-8")
    return found, dirs


def papers(local):
    inventory = list(csv.DictReader(open(OUT / "fulltext_inventory.csv", encoding="utf-8-sig")))
    inv = {(r["Sheet"], r["ID"]): r for r in inventory}
    claimed = defaultdict(set)  # digest -> DOIs the inventory assigns that PDF to
    for r in inventory:
        if r["SHA256"] and not r["Access"].startswith(NOT_A_PDF):
            claimed[r["SHA256"]].add(r["DOI"].lower())

    found, link = {}, {}  # link: union-find over row IDs joined by Same_chip

    def group(x):
        while link.setdefault(x, x) != x:
            link[x] = link[link[x]]
            x = link[x]
        return x

    paper_of = {}
    for sheet, name in SHEETS.items():
        for r in csv.DictReader(open(ROOT / "data" / f"{name}.csv", encoding="utf-8-sig")):
            doi = (r.get("DOI") or "").strip()
            key = doi.lower() or r["ID"]
            p = found.setdefault(key, {
                "Publisher": publisher(doi), "Venue": r["Venue"], "Year": r["Year"], "DOI": doi,
                "URL": f"https://doi.org/{doi}" if doi else r.get("Source", ""), "Title": r.get("Title", ""),
                "IDs": [], "rows": [], "Note": ""})
            p["IDs"].append(f"{sheet} {r['ID']}")
            p["rows"].append((r, inv.get((sheet, r["ID"]))))
            paper_of[r["ID"]] = key
            for other in re.split(r"[;,\s]+", r["Same_chip"] or ""):
                if other:
                    link[group(other)] = group(r["ID"])

    def is_local(key, p):
        if any(i and i["SHA256"] in local and not i["Access"].startswith(NOT_A_PDF) for _, i in p["rows"]):
            return True
        title = normalize(p["Title"])
        for sha, f in local.items():
            if claimed.get(sha, {key}) - {key}:
                continue  # the inventory assigns this PDF to another paper
            if f["doi"] and f["doi"] == key:
                return True
            if f["head"] and len(title) >= 24 and title in f["head"] and (not f["doi"] or f["doi"] == key):
                return True
            if len(title) >= 40 and f["folder"] == normalize(p["Venue"]) and title[:80] in f["file"]:
                return True
        return False

    out, skipped = [], []
    for key, p in found.items():
        p["local"] = is_local(key, p)
        if not p["local"] and any(i and i["Access"] == NO_ACCESS for _, i in p["rows"]):
            skipped.append(p)
            continue
        if any(r["Evidence"] == "Abstract only" for r, _ in p["rows"]):
            p["Need"] = "Abstract only"
            notes = {i["Access"] for _, i in p["rows"] if i and i["Access"] not in ("", "Needs full paper")}
            if p["local"]:
                notes.add("a local PDF exists but has not been read")
        elif not p["local"]:
            p["Need"] = "No local PDF"
            notes = set()
            for r, i in p["rows"]:
                src = r.get("Source", "")
                if src.startswith(("ISSCC_PAPERDB", "JSSC_PAPERDB")):
                    notes.add(f"read from the {src.split('_')[0]} text database")
                elif i and i["Access"].startswith("Slides"):
                    notes.add("only the slides are local")
                elif i and i["Access"].startswith("Public PDF (web"):
                    notes.add("read from a web copy")
                elif src.startswith("http") and "doi.org/" not in src:
                    notes.add("read from a web copy (" + re.sub(r"^https?://(www\.)?([^/]+).*", r"\2", src) + ")")
                else:
                    notes.add("PDF not found locally")
        else:
            continue
        p["Note"] = "; ".join(sorted(notes))
        out.append(p)
    chips = defaultdict(set)
    for rid, key in paper_of.items():
        chips[group(rid)].add(key)
    for p in out:  # point to another version of the same chip that is on disk
        keys = chips[group(p["rows"][0][0]["ID"])]
        others = sorted(found[k]["IDs"][0].split()[1] for k in keys if found[k] is not p and found[k]["local"])
        if others:
            p["Note"] = "; ".join(filter(None, [p["Note"], "other version local: " + ", ".join(others)]))
    return out, skipped


def anchor(text):
    return re.sub(r"[^a-z0-9 -]", "", text.lower()).replace(" ", "-")


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--pdf-dir", action="append", default=[], metavar="DIR_OR_GLOB",
                     help="extra folder (recursive) or glob pattern of local PDFs; remembered for later runs")
    args = cli.parse_args()
    local, extra = local_index(args.pdf_dir)
    P, skipped = papers(local)
    pubs = ["IEEE Xplore", "Optica Publishing Group", "IET Digital Library", "Other", "No DOI"]
    order = [n for n, _, _ in PARTS]
    short = {n: s for n, s, _ in PARTS}
    by = defaultdict(list)
    for p in P:
        by[(p["Need"], p["Publisher"], p["Venue"])].append(p)
    keys = sorted(by, key=lambda k: (order.index(k[0]), pubs.index(k[1]), -len(by[k]), k[2]))
    for k in keys:
        by[k].sort(key=lambda p: (-int(p["Year"]), p["DOI"]))
    head = {}
    for k in keys:
        split = sum(j[0] == k[0] and j[2] == k[2] for j in keys) > 1
        head[k] = f"{k[2]} ({k[1]}), {short[k[0]]}" if split else f"{k[2]}, {short[k[0]]}"

    fields = ["Need", "Publisher", "Venue", "Year", "DOI", "URL", "Title", "IDs", "Note"]
    with open(OUT / "needs_full_text.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for k in keys:
            for p in by[k]:
                w.writerow(dict(p, IDs=" | ".join(p["IDs"])))

    count = {n: sum(len(by[k]) for k in keys if k[0] == n) for n in order}
    folders = " and ".join(f"`{d.name}/`" for d in DEFAULT_DIRS)
    md = ["# Papers that still need full text", "",
          f"{len(P)} papers whose PDF is not on this computer, grouped by publisher and venue, newest first." if P else
          "Nothing to download: every paper that can be obtained has its PDF on this computer.", ""]
    if P:
        for i, (n, _, desc) in enumerate(PARTS, 1):
            md.append(f"{i}. **{n}** ({count[n]} papers): {desc}.")
    more = f" and {len(extra)} further location{'s' if len(extra) > 1 else ''} given with `--pdf-dir`" if extra else ""
    md += ["",
           f"Local PDFs were searched in {folders} next to the repository{more}. "
           "Regenerate with `python scripts/needs_fulltext.py` after `python scripts/build.py`. "
           "The same list as a spreadsheet: [needs_full_text.csv](needs_full_text.csv).", ""]
    if P:
        md += [
           *(["**IEEE Xplore:** open Advanced Search, then Command Search, and paste one query below. Each query holds "
              f"{BATCH} DOIs, which is one bulk download. Select all results and use Download PDFs."]
             if any(k[1] == "IEEE Xplore" for k in keys) else []),
           "**Optica and IET:** these have no bulk download, so open each DOI link.",
           "Put the PDFs and IEEE ZIP files in one folder, without unpacking or renaming them. "
           "`python scripts/fulltext.py <folder> --scan out.csv` matches files to rows by DOI and title.", "",
           "| Part | Publisher | Venue | Papers | Years |", "|---|---|---|---:|---|"]
    for k in keys:
        ys = [int(p["Year"]) for p in by[k]]
        span = str(min(ys)) if min(ys) == max(ys) else f"{min(ys)}–{max(ys)}"
        md.append(f"| {order.index(k[0]) + 1} | {k[1]} | [{k[2]}](#{anchor(head[k])}) | {len(by[k])} | {span} |")
    if P:
        md.append(f"| | **Total** | | **{len(P)}** | |")
    for i, (n, _, desc) in enumerate(PARTS, 1):
        if not count[n]:
            continue
        md += ["", f"## Part {i}: {short[n]} ({count[n]} papers)", "", desc[0].upper() + desc[1:] + "."]
        for k in [k for k in keys if k[0] == n]:
            rows = by[k]
            md += ["", f"### {head[k]}", "", f"{VENUE_NAME.get(k[2], k[2])}, {k[1]}, {len(rows)} papers.", ""]
            if k[1] == "IEEE Xplore":
                for j in range(0, len(rows), BATCH):
                    part = rows[j:j + BATCH]
                    md += [f"Command Search {j // BATCH + 1} ({len(part)} DOIs):", "", "```",
                           " OR ".join(f'"DOI":{p["DOI"]}' for p in part), "```", ""]
            md += ["| Year | DOI | Title | Survey rows | Note |", "|---|---|---|---|---|"]
            for p in rows:
                link = f"[{p['DOI']}]({p['URL']})" if p["DOI"] else p["URL"]
                title = p["Title"].replace("|", "/")
                md.append(f"| {p['Year']} | {link} | {title} | {', '.join(p['IDs'])} | {p['Note']} |")
    if skipped:
        skipped.sort(key=lambda p: (-int(p["Year"]), p["DOI"]))
        md += ["", f"## No access ({len(skipped)} papers)", "",
               "These papers cannot be obtained, so they are not requested. Their rows keep the abstract-level values.", "",
               "| Year | Venue | DOI | Title | Survey rows |", "|---|---|---|---|---|"]
        for p in skipped:
            md.append(f"| {p['Year']} | {p['Venue']} | [{p['DOI']}]({p['URL']}) | {p['Title'].replace('|', '/')} | "
                      f"{', '.join(p['IDs'])} |")
    md = [x for i, x in enumerate(md) if x or i == 0 or md[i - 1]]
    (OUT / "needs_full_text.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"{len(P)} papers -> data/verification/needs_full_text.csv and .md ({len(local)} local PDFs indexed), "
          f"{len(skipped)} without access left out")
    for k in keys:
        print(f"  {k[0]:14} {k[1]:24} {k[2]:8} {len(by[k])}")


if __name__ == "__main__":
    main()
