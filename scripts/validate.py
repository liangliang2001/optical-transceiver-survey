"""Check the master workbook xls/OpticalSurvey.xlsx.

    python scripts/validate.py            # report; exit code 1 if there are errors
    python scripts/validate.py --quiet    # errors and the warning count only

Errors block scripts/build.py (bad IDs, duplicate IDs, non-numeric numbers, broken
Same_chip links, missing Evidence).  Warnings are things a curator should look at
(values outside the suggested lists, implausible ranges, Power/Energy/Rate that do
not agree, sensitivities without OMA/Avg, ...); they never block the build.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import schema as S  # noqa: E402
import workbook as W  # noqa: E402

_PREFIXES = "|".join(sorted(set(S.VENUE_PREFIX.values()), key=len, reverse=True))   # TCASII before TCASI
ID_RE = re.compile(rf"^({_PREFIXES})(\d{{4}})_[A-Za-z0-9.][A-Za-z0-9.\-]*$")
DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")
EVIDENCE_OK = set(S.EVIDENCE) | {"Pending"}

# Plausible ranges (warnings only). Units as in schema.py.
RANGES = {
    "Year": (1990, 2030), "Node_nm": (3, 2000), "Wavelength_nm": (380, 1700), "Lanes": (1, 1024),
    "Rate_Gbps": (1e-8, 600), "Swing_Vppd": (0.05, 20), "BW_GHz": (1e-3, 250), "ER_dB": (0, 30),
    "OMA_dBm": (-40, 15), "TDECQ_dB": (0, 10), "Power_mW": (1e-3, 1e5), "Energy_pJb": (0.01, 1e5),
    "Area_mm2": (1e-5, 1000), "Cpd_fF": (1, 1e5), "Zt_dBOhm": (20, 130), "IRN_uArms": (1e-3, 100),
    "IRN_pA_rtHz": (0.1, 500), "Sens_dBm": (-60, 10), "WDM_ch": (1, 128), "Agg_Gbps": (1e-4, 1e5),
    "TX_pJb": (0.01, 1e4), "RX_pJb": (0.01, 1e4),
    "Baud_GBd": (1e-8, 300), "Gain_dB": (-10, 60), "Gain_range_dB": (0, 80), "THD_pct": (0, 50),
    "EO_BW_GHz": (1e-3, 250), "OE_BW_GHz": (1e-3, 250), "Pout_dBm": (-40, 20), "RLM": (0.5, 1),
    "Imod_mApp": (0.05, 500), "Ibias_mA": (0.05, 500), "Jitter_rms_ps": (0.01, 100), "Jitter_pp_ps": (0.1, 1000),
    "Resp_AW": (0.01, 100), "Overload_dBm": (-40, 15), "Imax_mApp": (1e-3, 50), "DR_dB": (0, 80),
    "GDV_ps": (0, 200), "Vout_mVppd": (10, 5000), "Ch_spacing_GHz": (10, 5000), "Shoreline_Gbps_mm": (0.1, 1e5),
    "Areal_Gbps_mm2": (0.1, 1e6), "Tuning_pJb": (1e-3, 1e3), "Laser_dBm": (-20, 30), "Link_margin_dB": (-5, 40),
    "Ch_loss_dB": (0, 80), "Latency_ns": (0.01, 1e5),
}
PERF_KEYS = {"Power_mW", "Energy_pJb", "Sens_dBm", "BW_GHz", "Zt_dBOhm", "ER_dB", "OMA_dBm", "Swing_Vppd",
             "IRN_uArms", "IRN_pA_rtHz", "TX_pJb", "RX_pJb", "Agg_Gbps", "TDECQ_dB", "Gain_dB", "THD_pct",
             "OE_BW_GHz", "EO_BW_GHz", "Overload_dBm", "Imax_mApp", "Jitter_rms_ps", "Shoreline_Gbps_mm"} | set(S.AFE_BASE)
RANGES.update({k: RANGES[b] for k, b in S.AFE_BASE.items()})


def _num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def check(data: dict | None = None):
    """Return (errors, warnings) as lists of strings. data: {sheet: rows} (read from the master if None)."""
    data = data or {s: W.read_sheet(s) for s in W.DATA_SHEETS}
    err, warn = [], []
    where = {}
    for s, rows in data.items():
        for r in rows:
            where.setdefault(r.get("ID", ""), set()).add(s)
    for s, rows in data.items():
        enums = {c[0]: c[3] for c in S.SHEETS[s] if isinstance(c[3], list)}
        ids = {}
        for i, r in enumerate(rows, start=2):
            rid = str(r.get("ID", "")).strip()
            tag = f"{s}:{rid or f'row {i}'}"
            if not rid:
                err.append(f"{tag}: missing ID")
                continue
            if rid in ids:
                err.append(f"{tag}: duplicate ID (rows {ids[rid]} and {i})")
            ids[rid] = i
            m = ID_RE.match(rid)
            if not m:
                err.append(f"{tag}: ID does not look like ISSCC<year>_<paper> / <VENUE><year>_<Name>[-suffix]")
            else:
                if S.VENUE_PREFIX.get(r.get("Venue")) != m.group(1):
                    err.append(f"{tag}: Venue '{r.get('Venue')}' does not match ID")
                if str(r.get("Year")) != m.group(2):
                    err.append(f"{tag}: Year '{r.get('Year')}' does not match ID")
            if r.get("Evidence") not in EVIDENCE_OK:
                err.append(f"{tag}: Evidence '{r.get('Evidence')}' not one of {sorted(EVIDENCE_OK)}")
            for k in S.NUMERIC[s]:
                v = r.get(k, "")
                if v == "":
                    continue
                if _num(v) is None:
                    err.append(f"{tag}: {k}='{v}' is not a number")
                    continue
                lo, hi = RANGES.get(k, (None, None))
                if lo is not None and not lo <= v <= hi:
                    warn.append(f"{tag}: {k}={v} outside plausible range [{lo}, {hi}]")
            for k, allowed in enums.items():
                v = r.get(k, "")
                if v != "" and v not in allowed:
                    warn.append(f"{tag}: {k}='{v}' not in suggested values")
            doi = str(r.get("DOI", "")).strip()
            if doi and not DOI_RE.match(doi):
                warn.append(f"{tag}: DOI '{doi}' looks malformed")
            if r.get("Venue") != "ISSCC" and not doi:
                warn.append(f"{tag}: {r.get('Venue')} row without DOI")
            for t in [x.strip() for x in str(r.get("Same_chip", "")).split(";") if x.strip()]:
                if t == rid:
                    err.append(f"{tag}: Same_chip points to itself")
                elif t not in where:
                    err.append(f"{tag}: Same_chip -> {t} does not exist")
                elif s in where[t]:
                    back = next(x for x in data[s] if x.get("ID") == t)
                    if rid not in [x.strip() for x in str(back.get("Same_chip", "")).split(";")]:
                        warn.append(f"{tag}: Same_chip -> {t} is not reciprocal")
            # internal consistency
            p, e, rate = _num(r.get("Power_mW")), _num(r.get("Energy_pJb")), _num(r.get("Rate_Gbps"))
            lanes, agg = _num(r.get("Lanes")) or 1, _num(r.get("Agg_Gbps"))
            if p and e and rate:
                cands = [rate, rate * lanes] + ([agg] if agg else [])
                if not any(0.6 <= p / c / e <= 1.6 for c in cands if c):
                    warn.append(f"{tag}: Power {p} mW / rate {rate} Gb/s (x{lanes:g} lanes) does not give Energy {e} pJ/b")
            if s == "TRX" and rate and agg and agg + 1e-9 < rate:
                warn.append(f"{tag}: Agg_Gbps {agg} < Rate_Gbps {rate}")
            if _num(r.get("Sens_dBm")) is not None and not r.get("Sens_type"):
                warn.append(f"{tag}: Sens_dBm without Sens_type (OMA/Avg)")
            if (p or e) and not r.get("Power_scope") and not r.get(f"{s}_scope") and s != "TRX":
                warn.append(f"{tag}: power/energy without Power_scope")
            if r.get("Evidence") in ("Full text (auto)", "Full text (cross-checked)", "Human verified") and not any(
                    _num(r.get(k)) is not None for k in PERF_KEYS):
                warn.append(f"{tag}: full-text row with no performance number")
    return err, warn


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)
    err, warn = check()
    for e in err:
        print("ERROR  ", e)
    if not a.quiet:
        for w in warn:
            print("warning", w)
    kinds = {}
    for w in warn:
        k = re.sub(r"^\S+: ", "", w)
        k = re.sub(r"-?\d[\d.]*(e-?\d+)?|'[^']*'", "#", k)
        kinds[k] = kinds.get(k, 0) + 1
    print(f"{len(err)} errors, {len(warn)} warnings")
    for k, n in sorted(kinds.items(), key=lambda x: -x[1]):
        print(f"  {n:4d} x {k}")
    return 1 if err else 0


if __name__ == "__main__":
    sys.exit(main())
