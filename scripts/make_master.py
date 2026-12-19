"""Create the master workbook xls/OpticalSurvey.xlsx (run once).

Rows: one per included paper and category (TX / RX / TRX) from
data/screening_fulltext.csv, plus legacy JSSC rows (2026 and pre-2006, outside
the local full-text corpus) migrated from the earlier CSV pass (archive/prototype_2026-10-21/data).
Performance cells start empty; curation batches fill them (apply_patch.py).

    python scripts/make_master.py            # refuses to overwrite
    python scripts/make_master.py --force
"""
import argparse
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paperdb as P  # noqa: E402
import schema as S  # noqa: E402
import workbook as W  # noqa: E402

DATA = P.REPO / "data"
LEGACY = P.REPO / "archive" / "prototype_2026-10-21" / "data"   # earlier CSV pass (local only, not in the repository)
MANUAL_INCLUDES = [  # below the keyword threshold but in scope (curator additions)
    dict(venue="ISSCC", year="2017", paper_no="29.2", category="TRX",
         title="A Transmitter and Receiver for 100Gb/s Coherent Networks with Integrated 4×64GS/s 8b ADCs and DACs in 20nm CMOS"),
]
FSO_FIX = {"10.1109/JSSC.2016.2636860": "TRX"}  # free-space optical BCI transceiver (FSO in scope)


def first_author(auth: str) -> str:
    a = re.sub(r"\b(Member|Senior|Fellow|Student|Life|IEEE|and)\b", " ", auth or "")
    a = re.split(r",|;|\s{3,}", a.strip())[0]
    return re.sub(r"[\d\*†‡]+", "", a).strip()


def surname(name: str) -> str:
    parts = [p for p in re.split(r"\s+", name) if p]
    s = parts[-1] if parts else "X"
    return re.sub(r"[^A-Za-z\-]", "", s) or "X"


def norm_tokens(t: str) -> set:
    t = t.lower().replace("gb/s", "gbs").replace("-", " ")
    return {w for w in re.findall(r"[a-z0-9]+", t) if w not in {"a", "an", "the", "with", "for", "in", "and", "of", "using", "based"}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if W.MASTER.exists() and not a.force:
        sys.exit(f"{W.MASTER} exists; use --force to rebuild from scratch (this discards workbook edits).")

    screen = list(csv.DictReader((DATA / "screening_fulltext.csv").open(encoding="utf-8-sig")))
    lit = list(csv.DictReader((LEGACY / "literature_review.csv").open(encoding="utf-8-sig")))
    lit_by_title = {re.sub(r"\W", "", r["title"].lower())[:60]: r for r in lit}

    # metadata from the databases
    isscc = {(p["year"], p["paper_no"]): p for p in P.iter_isscc_papers()}
    jssc = {r["rel_path"]: r for r in P.iter_jssc_papers(with_text=False)}

    for m in MANUAL_INCLUDES:
        screen.append(dict(m, doi="", session="", title_hits="", body_hits="", negative_hits="",
                           rel_path=isscc[(int(m["year"]), m["paper_no"])]["rel_path"], pages="",
                           decision="include", reason="curator addition (below keyword threshold)"))
    for r in screen:
        if r["doi"] in FSO_FIX:
            r["decision"], r["category"], r["reason"] = "include", FSO_FIX[r["doi"]], "free-space optical link"

    rows = {s: [] for s in S.SHEETS}
    used_ids = set()

    def uid(base):
        i, out = 0, base
        while out in used_ids:
            i += 1
            out = f"{base}-{chr(ord('a') + i)}"
        used_ids.add(out)
        return out

    for r in screen:
        if r["decision"] != "include":
            continue
        y = int(r["year"])
        if r["venue"] == "ISSCC":
            p = isscc[(y, r["paper_no"])]
            fa = first_author(p["authors"])
            base = f"ISSCC{y}_{r['paper_no']}"
            meta = dict(Venue="ISSCC", Year=y, Paper=r["paper_no"], DOI="", Title=p["title"],
                        Authors=f"{fa} et al." if fa else "", Source=f"ISSCC_PAPERDB:{p['rel_path']} p.{p['pages'][0]}-{p['pages'][-1]}")
        else:
            j = jssc[r["rel_path"]]
            fa = first_author(j["authors"])
            doi = j["doi"]
            title = j["title"]
            key = re.sub(r"\W", "", title.lower())[:60]
            if key in lit_by_title and lit_by_title[key]["doi"]:
                doi = lit_by_title[key]["doi"]           # publisher DOI from the earlier metadata pass
            if not re.match(r"10\.1109/(JSSC|4\.)", doi, re.I):
                doi = ""
            base = f"JSSC{y}_{surname(fa)}"
            meta = dict(Venue="JSSC", Year=y, Paper="", DOI=doi, Title=title,
                        Authors=f"{fa} et al." if fa else "", Source=f"JSSC_PAPERDB:{j['rel_path']}")
        for cat in r["category"].split(";"):
            row = {c: "" for c in S.columns(cat)}
            row.update(meta)
            row["ID"] = uid(base if len(r["category"].split(";")) == 1 else f"{base}-{cat}")
            row["Evidence"] = "Pending"
            rows[cat].append(row)

    # legacy rows (JSSC 2026 and < 2006) from the previous abstract-level pass
    legacy = {
        "TX": ("transmitter_survey.csv", dict(modulation="Modulation", technology="Technology", process_nm="Node_nm",
               lanes="Lanes", per_lane_rate_gbps="Rate_Gbps", driver_swing_vpp="Swing_Vppd", extinction_ratio_db="ER_dB",
               optical_oma_dbm="OMA_dBm", tdecq_db="TDECQ_dB", energy_pj_bit="Energy_pJb", power_mw="Power_mW",
               bandwidth_ghz="BW_GHz", equalization="Equalization", modulator_type="Device")),
        "RX": ("receiver_survey.csv", dict(modulation="Modulation", technology="Technology", process_nm="Node_nm",
               lanes="Lanes", per_lane_rate_gbps="Rate_Gbps", bandwidth_ghz="BW_GHz", transimpedance_db_ohm="Zt_dBOhm",
               irn_ua_rms="IRN_uArms", irn_pa_sqrt_hz="IRN_pA_rtHz", sensitivity_dbm="Sens_dBm", sensitivity_type="Sens_type",
               energy_pj_bit="Energy_pJb", power_mw="Power_mW", equalization="Equalization")),
        "TRX": ("transceiver_survey.csv", dict(modulation="Modulation", technology="Technology", process_nm="Node_nm",
                lanes="Lanes", per_lane_rate_gbps="Rate_Gbps", total_energy_pj_bit="Energy_pJb", total_power_mw="Power_mW",
                power_scope="Power_scope", optical_ber="BER", link_loss_db="")),
    }
    for sheet, (fn, mp) in legacy.items():
        for o in csv.DictReader((LEGACY / fn).open(encoding="utf-8-sig")):
            y = int(o["year"])
            if 2006 <= y <= 2025 or o.get("scope") == "相关组件":
                continue
            row = {c: "" for c in S.columns(sheet)}
            fa = first_author(o["authors"].replace(";", ","))
            row.update(Venue="JSSC", Year=y, DOI=o["doi"], Title=o["title"], Authors=f"{fa} et al." if fa else "",
                       Source=o.get("source_url", ""), Evidence="Abstract only" if o["record_type"] != "待补数据" else "Pending")
            for src, dst in mp.items():
                if dst and o.get(src, "") != "":
                    row[dst] = o[src]
            if sheet != "TRX":
                scope = o.get("energy_scope") or o.get("power_scope") or ""
                row["Power_scope"] = scope
            if o.get("sensitivity_ber"):
                row["Sens_BER"] = o["sensitivity_ber"]
            elif o.get("sensitivity_ser"):
                row["Sens_BER"] = f"SER {o['sensitivity_ser']}"
            row["Notes"] = o.get("notes", "")
            row["ID"] = uid(f"JSSC{y}_{surname(fa)}")
            rows[sheet].append(row)

    # companion papers (same chip): ISSCC paper later extended in JSSC (best JSSC match per ISSCC row)
    for sheet, rr in rows.items():
        isc = [r for r in rr if r["Venue"] == "ISSCC"]
        pairs = {}
        for j in (r for r in rr if r["Venue"] == "JSSC"):
            tj = norm_tokens(j["Title"])
            best, score = None, 0.0
            for i in isc:
                if not (i["Year"] <= j["Year"] <= i["Year"] + 3):
                    continue
                ti = norm_tokens(i["Title"])
                s = len(ti & tj) / max(1, len(ti | tj))
                if j["Authors"] and i["Authors"] and surname(j["Authors"].split(" et al")[0]) == surname(i["Authors"].split(" et al")[0]):
                    s += 0.25
                if s > score:
                    best, score = i, s
            if best and score >= 0.45 and score > pairs.get(best["ID"], (None, 0))[1]:
                pairs[best["ID"]] = (j, score, best)
        for _, (j, score, best) in pairs.items():
            j["Same_chip"], best["Same_chip"] = best["ID"], j["ID"]
            print(f"  same chip ({score:.2f}) {sheet}: {best['ID']} <-> {j['ID']}")

    for s in rows:
        rows[s].sort(key=lambda r: (-int(r["Year"]), r["Venue"], [int(x) for x in re.findall(r"\d+", r["Paper"])] or [999], r["ID"]))

    # screening sheet: full-text screen + legacy literature outside the corpus years
    scr_rows = []
    for r in screen:
        scr_rows.append(dict(Venue=r["venue"], Year=int(r["year"]), Paper=r["paper_no"], DOI=r["doi"], Title=r["title"],
                             Decision=r["decision"], Category=r["category"], Reason=r["reason"],
                             Hits=f"{r['title_hits']}/{r['body_hits']}/{r['negative_hits']}", Source=r["rel_path"]))
    for r in lit:
        y = int(r["year"])
        if 2006 <= y <= 2025:
            continue
        dec = "related" if r["scope"] == "相关组件" else "include"
        scr_rows.append(dict(Venue="JSSC", Year=y, Paper="", DOI=r["doi"], Title=r["title"], Decision=dec,
                             Category=r["category"].replace("/", ";"), Reason="legacy abstract-level (outside full-text DB years)",
                             Hits="", Source=r["publisher_url"]))
    scr_rows.sort(key=lambda r: (-r["Year"], r["Venue"], r["Decision"] != "include", r["Title"]))

    W.write_master(rows, scr_rows)
    print({s: len(v) for s, v in rows.items()}, "screening", len(scr_rows), "->", W.MASTER.relative_to(P.REPO))


if __name__ == "__main__":
    main()
