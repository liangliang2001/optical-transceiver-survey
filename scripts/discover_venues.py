"""Find optical TX / RX / TRX papers in venues outside the local ISSCC/JSSC full-text corpus.

    python scripts/discover_venues.py                 # Crossref discovery -> data/candidates/other_venues.csv
    python scripts/discover_venues.py --abstracts     # also fetch abstracts from OpenAlex (by DOI, 50 per request)
    python scripts/discover_venues.py --venues SSCL TCAS-II
    python scripts/discover_venues.py --venues OFC ECOC PTL BCICTS --abstracts --out data/candidates/optics_venues.csv
    python scripts/discover_venues.py --venues RFIC IEDM --abstracts --out data/candidates/rfic_iedm.csv

Sources (public bibliographic metadata, no account or key):
  * Crossref REST API  - journals are enumerated completely by ISSN; conference proceedings are
    searched per keyword and kept only when the container title is the right conference.
  * OpenAlex           - abstracts by DOI (Crossref has none for IEEE). The free tier is a small
    daily budget; one request covers 50 DOIs.
Requests carry a generic User-Agent and no personal data. Raw responses and abstracts are cached in
data/candidates/.cache/ (git-ignored; abstracts are publisher text and stay local).

A title prefilter marks each paper:
  strong   - optical-link vocabulary in the title (optical, photonic, VCSEL, MZM, PON, ...)
  medium   - circuit vocabulary that is usually optical (transimpedance, burst-mode, modulator driver)
  excluded - matched, but also names an out-of-scope use (LiDAR, imaging, biomedical, sigma-delta, ...)
Papers with no hit are dropped. The screening decision itself is made by the curator and stored in
the workbook's Screening sheet.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import workbook as W  # noqa: E402

OUT = W.REPO / "data" / "candidates" / "other_venues.csv"
CACHE = W.REPO / "data" / "candidates" / ".cache"
UA = {"User-Agent": "optical-survey-discovery/0.2 (python urllib)"}
YEARS = (2006, 2026)

# code: (kind, ISSNs or container-title regex, Crossref container query)
VENUES = {
    "VLSI":    ("conf", r"Symposium on VLSI (Circuits|Technology and Circuits)|\(VLSI[- ]Circuits\)|VLSI Technology and Circuits",
                "Symposium on VLSI Circuits"),
    "CICC":    ("conf", r"Custom Integrated Circuits Conference", "Custom Integrated Circuits Conference"),
    "ESSCIRC": ("conf", r"ESSCIRC|European Solid[- ]State Circuits|ESSERC", "European Solid-State Circuits Conference ESSCIRC"),
    "A-SSCC":  ("conf", r"Asian Solid[- ]State Circuits|A-SSCC", "Asian Solid-State Circuits Conference"),
    "SSCL":    ("journal", ["2573-9603"], None),
    "OJSSCS":  ("journal", ["2644-1349"], None),
    "TCAS-I":  ("journal", ["1549-8328", "1558-0806"], None),
    "TCAS-II": ("journal", ["1549-7747", "1558-3791"], None),
    "JLT":     ("journal", ["0733-8724", "1558-2213"], None),
    "TMTT":    ("journal", ["0018-9480", "1557-9670"], None),
    # MWTL with its predecessors MWCL (2001-2022) and Microwave and Guided Wave Letters; no circuit-word requirement,
    # because optical-receiver titles there often have none (batches 31-32)
    "MWTL":    ("journal", ["2771-957X", "2771-9588", "1531-1309", "1558-1764", "1051-8207"], None),
    # optics venues: circuit papers are a small minority, so they are searched with circuit keywords (below)
    "OFC":     ("conf", r"Optical Fib(?:er|re) Communications? Conference|OFC/NFOEC|National Fiber Optic Engineers",
                "Optical Fiber Communication Conference"),
    "ECOC":    ("conf", r"European Conference (?:on|and Exhibition on) Optical Communications?|\bECOC\b",
                "European Conference on Optical Communication"),
    "PTL":     ("journal", ["1041-1135", "1941-0174"], None),
    "BCICTS":  ("conf", r"BiCMOS and Compound Semiconductor Integrated Circuits",
                "BiCMOS and Compound Semiconductor Integrated Circuits and Technology Symposium"),
    "RFIC": ("annual", 275, "IEEE Radio Frequency Integrated Circuits Symposium"),
    "IEDM": ("annual", 650, "IEEE International Electron Devices Meeting"),
}
# In these journals optical words are everywhere; a title must also name a circuit.
CIRCUIT = re.compile(r"\bcmos|bicmos|\bsige\b|\binp\b|\bd?hbt|integrated circuits?\b|\bics?\b|\basics?\b|transimpedance|"
                     r"\btias?\b|driver|electronic[- ]photonic|photonic[- ]electronic|\beics?\b|front[- ]end|"
                     r"clock and data|\bcdr\b|finfet|\bsoi\b|\bchip\b|monolithic|co-?integrat|3-?d[- ]integrat|"
                     r"limiting amplifier|equaliz", re.I)
# JLT is mostly devices and transmission experiments: only explicit electronics count there.
CIRCUIT_JLT = re.compile(r"\bcmos|bicmos|\bsige\b|\bd?hbts?\b|electronic integrated|\bics?\b|\basics?\b|transimpedance|"
                         r"\btias?\b|driver|electronic[- ]photonic|photonic[- ]electronic|\beics?\b|limiting amplifier|"
                         r"clock and data|\bcdr\b|finfet|front[- ]end", re.I)
# OFC / ECOC / PTL: like JLT, plus the words optics papers use for electronic TX/RX chips.
CIRCUIT_OPT = re.compile(CIRCUIT_JLT.pattern + r"|\bchip(let)?s?\b|optical engine|linear[- ]drive|direct[- ]drive|"
                         r"electronic|pj/b|energy[- ]efficient|\bafe\b|analog front", re.I)
REQUIRE = {"JLT": CIRCUIT_JLT, "TMTT": CIRCUIT, "OFC": CIRCUIT_OPT, "ECOC": CIRCUIT_OPT, "PTL": CIRCUIT_OPT,
           "BCICTS": CIRCUIT}
KEYWORDS = ["optical receiver", "optical transmitter", "optical transceiver", "optical link", "optical interconnect",
            "transimpedance amplifier", "VCSEL driver", "laser driver", "modulator driver", "silicon photonic",
            "microring modulator", "Mach-Zehnder modulator", "photodiode", "photodetector receiver",
            "burst-mode receiver", "visible light communication", "optical wireless", "free-space optical",
            "coherent optical", "PAM-4 optical", "electro-absorption modulator", "co-packaged optics",
            "optoelectronic", "fiber", "WDM transceiver", "linear driver", "TIA", "PON"]
# For the optics conferences the search terms are electronic (optical words would return every paper).
KEYWORDS_OPT = ["transimpedance amplifier", "TIA", "driver", "VCSEL driver", "modulator driver", "laser driver",
                "CMOS", "BiCMOS", "SiGe", "InP DHBT", "FinFET", "integrated circuit", "electronic-photonic",
                "electronic integrated circuit", "co-packaged optics", "linear drive", "linear pluggable optics",
                "optical engine", "receiver IC", "transmitter IC", "transceiver chip", "burst-mode receiver",
                "clock and data recovery", "limiting amplifier", "analog equalizer", "energy-efficient optical link",
                "pJ/bit", "low-power optical transceiver", "analog front-end", "monolithic electronic photonic",
                "3D integrated silicon photonic", "flip-chip", "chiplet optical I/O"]
CONF_KEYWORDS = {"OFC": KEYWORDS_OPT, "ECOC": KEYWORDS_OPT}

STRONG = re.compile(r"optic|photon|opto|vcsel|\blaser|photodiode|photo-?detector|photo-?receiver|mach[- ]zehnder|\bmzm|"
                    r"micro-?ring|ring[- ]modulator|ring resonator|electro-?absorption|\beam\b|\beml\b|\bdml\b|\bpon\b|"
                    r"visible[- ]light|\bvlc\b|\bli-?fi\b|free[- ]space|fib(er|re)|\bwdm|co-?packaged|\bcpo\b|lightwave|"
                    r"\bapd\b|avalanche photo|\bsiph", re.I)
MEDIUM = re.compile(r"transimpedance|trans-impedance|\btias?\b|burst[- ]mode|modulator driver|linear driver|"
                    r"coherent|\b(56|100|112|200|224|400|800)\s*g(b|baud)", re.I)
OUT_OF_SCOPE = re.compile(r"lidar|ranging|time[- ]of[- ]flight|\btof\b|image sensor|imager|imaging|camera|biosens|"
                          r"biomedical|neural|\becg\b|\beeg\b|ultraso|\bppg\b|photoplethysm|oximet|fluoresc|spectro|"
                          r"optogenetic|display|\bspad|quantum (comput|key|random)|phased[- ]array|beam[- ]steer|optical neural|"
                          r"photonic (computing|accelerat|tensor|matrix)|ambient light|proximity|sigma[- ]delta|"
                          r"delta[- ]sigma|σδ|δσ|\bmems\b|gyroscope|radar|wireless power|optical flow|mouse|"
                          r"sensor readout|readout ic|x-ray|gamma|scintillat|pet detector|photon[- ]count|"
                          r"optical character|\bopto-?coupler|galvanic|isolator|microwave photonic|optoelectronic oscillator|"
                          r"photonic (adc|analog-to-digital|sampl)|photomixer|terahertz|\bthz\b|frequency comb|"
                          r"current sens|power amplifier|mixer|antenna|radio-over-fiber|electro-optic sampling", re.I)


def _get(url: str, tries: int = 4):
    key = hashlib.sha1(url.encode()).hexdigest()
    f = CACHE / "http" / f"{key}.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                data = json.load(r)
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps(data), encoding="utf-8")
            return data
        except Exception as e:  # noqa: BLE001
            if k == tries - 1:
                raise
            print(f"  retry {k + 1} after {e}", file=sys.stderr)
            time.sleep(5 * (k + 1))


SELECT = "DOI,title,issued,author,container-title,volume,issue,page,type"


def _items_journal(issns):
    flt = ",".join([f"issn:{i}" for i in issns] + [f"from-pub-date:{YEARS[0]}-01-01", f"until-pub-date:{YEARS[1]}-12-31"])
    cursor, out = "*", []
    while True:
        q = urllib.parse.urlencode({"filter": flt, "rows": 1000, "cursor": cursor, "select": SELECT})
        msg = _get("https://api.crossref.org/works?" + q)["message"]
        out += msg["items"]
        print(f"  ISSN {issns[0]}: {len(out)}/{msg['total-results']} records", flush=True)
        if not msg["items"] or len(out) >= msg["total-results"]:
            return out
        cursor = msg["next-cursor"]


def _items_conf(regex, cquery, keywords=KEYWORDS, rows=400):
    out = {}
    for n, kw in enumerate(keywords, start=1):
        print(f"  {cquery[:40]}: keyword {n}/{len(keywords)} ({kw})", flush=True)
        q = urllib.parse.urlencode({"query.bibliographic": kw, "query.container-title": cquery, "rows": rows,
                                    "filter": f"from-pub-date:{YEARS[0]}-01-01,until-pub-date:{YEARS[1]}-12-31",
                                    "select": SELECT})
        for it in _get("https://api.crossref.org/works?" + q)["message"]["items"]:
            if re.search(regex, " ".join(it.get("container-title") or [])):
                out[it["DOI"].lower()] = it
    return list(out.values())


def _annual_items(code, limit, title):
    """Venue search by year. Reject similar meetings such as RFIT and EDTM."""
    prefix = re.compile(r"10\.1109/" + code.lower() + r"(?:\d{4,6})?\.")
    for year in range(max(2007, YEARS[0]), YEARS[1] + 1):
        flt = (f"type:proceedings-article,from-pub-date:{year}-01-01,"
               f"until-pub-date:{year}-12-31,prefix:10.1109")
        q = urllib.parse.urlencode({"query.container-title": title, "filter": flt, "rows": limit,
                                    "select": "DOI,title,container-title,issued,page,author"})
        records = _get("https://api.crossref.org/works?" + q)["message"]["items"]
        if records and prefix.match(records[-1]["DOI"].lower()):
            raise ValueError(f"Raise the search limit for {code} {year} before continuing")
        for item in records:
            if prefix.match(item["DOI"].lower()):
                # The query filters to proceedings articles and omits type from select.
                yield dict(item, type="proceedings-article")
        time.sleep(.9)


_LINK = re.compile(
    r"optic|photonic|opto-?electronic|trans[- ]?impedance|\btia\b|vcsel|\bpon\b|burst.mode|\bmzm|mach.zehnder|"
    r"si-?photon|siph\b|microring|micro-ring|modulator driver|laser driver|co.packaged|cpo\b|wdm\b|photo-?receiver|"
    r"photo-?detector|photodiodes?|opto-?receiver|opto-?coupler|plasmonic|electroabsorption|electro.absorption|"
    r"\bLiFi\b|visible.light|laser diode|fiber.optic|photoreceiver|gbau?d\b|fj/b|pj/b|"
    r"\b(?:pam[ -]?[48]|[0-9]+.?gb/s|[0-9]+.?gbps)\b", re.I)
_OTHER = re.compile(
    r"photo(litho|resist)|image sensor|lidar|quantum (dot|comput|key)|biolog|bio-|gas sensor|retina|display|"
    r"photovoltaic|optogen|photocurrent mapping|photon counting|solar|x-ray|photomemory|phototransistor|neural|"
    r"synap|artificial|photodoping|transistor memory|electrochromic|spectroscop|tunneling optical|biosens|"
    r"nonvolatile|optical lithography|imaging|microscope", re.I)


def annual_filter(title):
    hits = sorted({m[0].lower() for m in _LINK.finditer(title)})
    if not hits or (_OTHER.search(title) and "wireless optical communications" not in title.lower()):
        return None, ""
    return ("strong" if STRONG.search(title) else "medium"), "/".join(hits)


def _clean(t: str) -> str:
    t = re.sub(r"<[^>]+>", "", t or "")
    t = t.replace("$\\Omega$", "Ω").replace("\\Omega", "Ω").replace("$", "").replace("{", "").replace("}", "")
    return re.sub(r"\s+", " ", t).strip()


def prefilter(title: str):
    strong = sorted({m.group(0).lower() for m in STRONG.finditer(title)})
    medium = sorted({m.group(0).lower() for m in MEDIUM.finditer(title)})
    if not strong and not medium:
        return None, ""
    bad = sorted({m.group(0).lower() for m in OUT_OF_SCOPE.finditer(title)})
    level = "excluded" if bad else ("strong" if strong else "medium")
    return level, "/".join(strong + medium) + (f" | out-of-scope: {'/'.join(bad)}" if bad else "")


def discover(venues):
    rows = []
    for code in venues:
        kind, spec, cq = VENUES[code]
        if kind == "journal":
            items = _items_journal(spec)
        elif kind == "annual":
            items = list(_annual_items(code, spec, cq))
        elif code in CONF_KEYWORDS:
            items = _items_conf(spec, cq, CONF_KEYWORDS[code], rows=1000)
        else:
            items = _items_conf(spec, cq)
        kept = 0
        for it in items:
            if it.get("type") not in ("journal-article", "proceedings-article"):
                continue
            title = _clean(" ".join(it.get("title") or []))
            year = (it.get("issued", {}).get("date-parts") or [[None]])[0][0]
            if not title or not year or not (YEARS[0] <= year <= YEARS[1]):
                continue
            if kind == "annual":
                title = html.unescape(html.unescape(title))
                title = re.sub(r"\\(?:text|mathrm|mathbf|boldsymbol|mathit)", "", title)
                level, hits = annual_filter(title)
            else:
                level, hits = prefilter(title)
            if not level or (code in REQUIRE and not REQUIRE[code].search(title)):
                continue
            au = it.get("author") or []
            first = (au[0].get("family") or au[0].get("name") or "") if au else ""
            rows.append({"Venue": code, "Year": year, "DOI": it["DOI"].lower(), "Title": title,
                         "First_author": first, "Authors": "; ".join(
                             f"{a.get('given', '')} {a.get('family', a.get('name', ''))}".strip() for a in au[:12]),
                         "Container": _clean(" ".join(it.get("container-title") or [])),
                         "Volume": it.get("volume", ""), "Issue": it.get("issue", ""), "Pages": it.get("page", ""),
                         "Prefilter": level, "Hits": hits})
            kept += 1
        print(f"{code:8s} {len(items):6d} records, {kept:4d} kept by the title prefilter")
    rows.sort(key=lambda r: (r["Venue"], -r["Year"], r["Title"]))
    seen, uniq = set(), []
    for r in rows:
        if r["DOI"] not in seen:
            seen.add(r["DOI"])
            uniq.append(r)
    return uniq


def fetch_abstracts(dois):
    """{doi: abstract} from OpenAlex, cached in .cache/abstracts.json."""
    f = CACHE / "abstracts.json"
    have = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    todo = [d for d in dois if d not in have]
    for i in range(0, len(todo), 50):
        chunk = todo[i:i + 50]
        q = urllib.parse.urlencode({"filter": "doi:" + "|".join(chunk), "per-page": 50,
                                    "select": "doi,abstract_inverted_index"})
        req = urllib.request.Request("https://api.openalex.org/works?" + q, headers=UA)
        with urllib.request.urlopen(req, timeout=90) as r:
            left = r.headers.get("X-RateLimit-Remaining")
            res = json.load(r)["results"]
        got = {}
        for w in res:
            inv = w.get("abstract_inverted_index") or {}
            pos = sorted((p, word) for word, ps in inv.items() for p in ps)
            got[(w.get("doi") or "").lower().replace("https://doi.org/", "")] = " ".join(wd for _, wd in pos)
        for d in chunk:
            have[d] = got.get(d, "")
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(have), encoding="utf-8")
        print(f"  abstracts {i + len(chunk)}/{len(todo)} (OpenAlex requests left today: {left})")
        time.sleep(0.3)
    return have


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--venues", nargs="*", default=list(VENUES))
    ap.add_argument("--abstracts", action="store_true", help="fetch abstracts (OpenAlex) for strong/medium papers")
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    rows = discover(a.venues)
    if a.abstracts:
        abs_ = fetch_abstracts([r["DOI"] for r in rows if r["Prefilter"] != "excluded"])
        for r in rows:
            r["Has_abstract"] = "Y" if abs_.get(r["DOI"]) else ""
    out = Path(a.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    print(Counter((r["Venue"], r["Prefilter"]) for r in rows))
    print(f"{len(rows)} candidates -> {out.relative_to(W.REPO)}")


if __name__ == "__main__":
    main()
