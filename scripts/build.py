"""Regenerate every output from the master workbook xls/OpticalSurvey.xlsx.

    python scripts/build.py              # validate, then CSV snapshots + plots + dashboard
    python scripts/build.py --no-plots   # skip matplotlib (CSV + dashboard only)
    python scripts/build.py --force      # build even if validate.py reports errors

Outputs (all regenerated, never edit them by hand):
    data/transmitter_survey.csv, receiver_survey.csv, transceiver_survey.csv   one row per design point
    data/screening.csv, data/field_dictionary.csv
    plots/*.png + *.svg                                                         Murmann-style scatter plots
    docs/index.html                                                             self-contained dashboard

Derived columns (added to the CSVs and the dashboard, never typed in the workbook):
    Group           colour group used in the plots (device / receiver scope / platform family)
    Energy_calc_pJb Energy_pJb if reported, else Power_mW / Rate_Gbps (TRX: Power_mW / Agg_Gbps)
    Energy_basis    "reported", "Power/Rate" or "Power/Agg"
    FoM_TIA         10^(Zt_dBOhm/20) * BW_GHz / Power_mW  [Ohm*GHz/mW], RX rows with RX_scope TIA or AFE
    Primary         "Y" for one row per chip: conference and journal versions (Same_chip) count once;
                    the row with better evidence / more numbers wins (journal on a tie)
    Duplicate_of    for Primary = "N": the row that represents the chip
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import math
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import schema as S  # noqa: E402
import validate as V  # noqa: E402
import workbook as W  # noqa: E402

REPO = W.REPO
DATA, PLOTS, DOCS = REPO / "data", REPO / "plots", REPO / "docs"
CSV_NAMES = {"TX": "transmitter_survey.csv", "RX": "receiver_survey.csv", "TRX": "transceiver_survey.csv"}
EVID_RANK = {"Human verified": 4, "Full text (cross-checked)": 3, "Full text (auto)": 2, "Abstract only": 1, "Pending": 0}
DERIVED_COLS = {"TX": ["Group", "Energy_calc_pJb", "Energy_basis", "Primary", "Duplicate_of"],
                "RX": ["Group", "Energy_calc_pJb", "Energy_basis", "FoM_TIA", "Primary", "Duplicate_of"],
                "TRX": ["Group", "Energy_calc_pJb", "Energy_basis", "Primary", "Duplicate_of"]}

# Colour groups: three hues + neutral "Other". Checked with the dataviz palette validator on all pairs (scatter):
# worst colour-blind separation dE 10.5 light / 10.9 dark (target 8), normal vision 17.8 / 19.6 (floor 15),
# every hue >= 3:1 against its surface (#ffffff light, #152233 dark).
GROUPS = {"TX": ["VCSEL", "Microring (MRM)", "MZM / EAM", "Other device"],
          "RX": ["TIA / AFE", "Full RX (CDR, EQ, ADC)", "Coherent", "Scope not stated"],
          "TRX": ["VCSEL", "Silicon photonics", "DSP-based", "Other platform"]}
LIGHT = ["#2166c4", "#e0602a", "#129a74", "#444b57"]
DARK = ["#4a8ee8", "#ec7440", "#22b08a", "#c5ccd6"]
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
SHEET_NAME = {"TX": "Optical transmitters and drivers", "RX": "Optical receivers and TIAs",
              "TRX": "Optical transceivers and links"}


def num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def links(r):
    return [t.strip() for t in str(r.get("Same_chip", "")).split(";") if t.strip()]


def group(sheet, r):
    g = GROUPS[sheet]
    if sheet == "TX":
        d = r.get("Device", "")
        return g[0] if d == "VCSEL" else g[1] if d == "MRM" else \
            g[2] if d in ("MZM", "Segmented MZM", "IQ-MZM", "EML/EAM") else g[3]
    if sheet == "RX":
        if r.get("Link_type") == "Coherent" or r.get("RX_scope") == "Coherent AFE":
            return g[2]
        sc = r.get("RX_scope", "")
        return g[0] if sc in ("TIA", "AFE") else g[1] if sc in ("RX", "RX+ADC/DSP") else g[3]
    p = r.get("Platform", "")
    return g[0] if p == "VCSEL" else g[1] if p in ("SiPh-MRM", "SiPh-MZM", "Monolithic EPIC") else \
        g[2] if p in ("PAM4 DSP", "Coherent DSP", "PAM4 retimer") else g[3]


def derive(data):
    for s, rows in data.items():
        for r in rows:
            e, p, rate, agg = (num(r.get(k)) for k in ("Energy_pJb", "Power_mW", "Rate_Gbps", "Agg_Gbps"))
            basis = ""
            if e is not None:
                basis = "reported"
            elif p and s == "TRX" and agg:
                e, basis = p / agg, "Power/Agg"
            elif p and s != "TRX" and rate:
                e, basis = p / rate, "Power/Rate"
            r["Energy_calc_pJb"] = round(e, 4) if e is not None else ""
            r["Energy_basis"] = basis
            if s == "RX":
                zt, bw = num(r.get("Zt_dBOhm")), num(r.get("BW_GHz"))
                ok = zt is not None and bw and p and r.get("RX_scope") in ("TIA", "AFE")
                r["FoM_TIA"] = round(10 ** (zt / 20) * bw / p, 1) if ok else ""
            r["Group"] = group(s, r)
        _primary(s, rows)


def _primary(sheet, rows):
    by = {r["ID"]: r for r in rows}
    skip = {"Year", "Node_nm", "Lanes", "Wavelength_nm"}

    def score(r):
        filled = sum(1 for k in S.NUMERIC[sheet] if k not in skip and num(r.get(k)) is not None)
        return EVID_RANK.get(r.get("Evidence"), 0), filled, r.get("Venue") in S.JOURNALS

    for r in rows:
        r["Primary"], r["Duplicate_of"] = "Y", ""
    for r in rows:
        rivals = [by[t] for t in links(r) if t in by and by[t].get("Venue") != r.get("Venue")]
        best = max(rivals, key=score, default=None)
        if best is not None and score(best) > score(r):
            r["Primary"], r["Duplicate_of"] = "N", best["ID"]


# ----------------------------------------------------------------------------------------- CSV
def write_csvs(data, screening):
    DATA.mkdir(exist_ok=True)
    for s, rows in data.items():
        cols = S.columns(s) + DERIVED_COLS[s]
        with (DATA / CSV_NAMES[s]).open("w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    names = ["Venue", "Year", "Paper", "DOI", "Title", "Decision", "Category", "Reason", "Hits", "Source"]
    with (DATA / "screening.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=names, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(screening)
    with (DATA / "field_dictionary.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["Sheet", "Column", "Unit", "Definition", "Suggested values"])
        for s in W.DATA_SHEETS:
            for name, unit, desc, kind in S.SHEETS[s]:
                w.writerow([s, name, unit, desc, ", ".join(kind) if isinstance(kind, list) else kind])
            for name, unit, desc in S.DERIVED[s]:
                w.writerow([s, name, unit, desc, "derived by build.py"])


# --------------------------------------------------------------------------------------- plots
def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    have = {f.name for f in font_manager.fontManager.ttflist}
    plt.rcParams.update({
        "font.family": [f for f in ("Segoe UI", "Helvetica", "Arial", "DejaVu Sans") if f in have] or ["DejaVu Sans"],
        "font.size": 9, "axes.edgecolor": AXIS, "axes.linewidth": 0.8, "axes.labelcolor": INK2,
        "xtick.color": INK2, "ytick.color": INK2, "xtick.major.size": 0, "ytick.major.size": 0,
        "xtick.minor.size": 0, "ytick.minor.size": 0, "axes.grid": True, "axes.grid.which": "major",
        "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True, "legend.frameon": False,
        "svg.fonttype": "none", "svg.hashsalt": "optical-survey", "figure.dpi": 100,
    })
    return plt


def _fmt_axis(ax, which, log, is_year=False):
    from matplotlib.ticker import FuncFormatter, LogLocator, MaxNLocator
    axis = ax.xaxis if which == "x" else ax.yaxis
    (ax.set_xscale if which == "x" else ax.set_yscale)("log" if log else "linear")
    if log:
        lo, hi = (ax.get_xlim() if which == "x" else ax.get_ylim())
        subs = (1.0, 2.0, 5.0) if math.log10(hi / lo) < 3.5 else (1.0,)
        axis.set_major_locator(LogLocator(base=10, subs=subs))
        axis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    elif is_year:
        axis.set_major_locator(MaxNLocator(integer=True, nbins=8))


VCLASS_MARK = {"ISSCC": "o", "JSSC": "s", "Other conference": "^", "Other journal": "D"}


def venue_class(r):
    v = r.get("Venue", "")
    return v if v in ("ISSCC", "JSSC") else "Other journal" if v in S.JOURNALS else "Other conference"


def is_slow(r):
    """Visible-light and imaging links below 1 Gb/s would stretch every axis; the plots leave them out and say so."""
    return (num(r.get("Rate_Gbps")) or 1) < 1


def scatter(plt, sheet, rows, x, y, *, logx, logy, title, xlabel, ylabel, note, fname, shape=None):
    """shape: None -> marker by venue class (ISSCC circle, JSSC square, other conference triangle,
    other journal diamond); or (column, {value: marker, ...})."""
    from matplotlib.lines import Line2D
    pts = [r for r in rows if r["Primary"] == "Y" and num(r.get(x)) is not None and num(r.get(y)) is not None
           and (not logx or r[x] > 0) and (not logy or r[y] > 0)]
    slow = [r for r in pts if is_slow(r)]
    pts = [r for r in pts if not is_slow(r)]
    if not pts:
        return None
    if slow:
        note += f"\n{len(slow)} design{'s' if len(slow) > 1 else ''} below 1 Gb/s not shown."
    fig, ax = plt.subplots(figsize=(7.4, 4.5))
    fig.subplots_adjust(left=0.09, right=0.72, top=0.86, bottom=0.19)
    groups = GROUPS[sheet]
    if shape is None:
        shape_map, key = VCLASS_MARK, venue_class
    else:
        shape_map, key = shape[1], (lambda r, c=shape[0]: r.get(c) or "Not stated")
    for gi, g in enumerate(groups):
        for sv, mk in shape_map.items():
            sel = [r for r in pts if r["Group"] == g and key(r) == sv]
            if sel:
                ax.scatter([r[x] for r in sel], [r[y] for r in sel], s=44, marker=mk, zorder=3,
                           facecolors=LIGHT[gi], edgecolors="white", linewidths=1.0)
    _fmt_axis(ax, "x", logx, is_year=(x == "Year"))
    _fmt_axis(ax, "y", logy, is_year=(y == "Year"))
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    cnt = Counter(r["Group"] for r in pts)
    h = [Line2D([], [], ls="", marker="o", ms=7, mfc=LIGHT[i], mec="white", label=f"{g}  ({cnt[g]})")
         for i, g in enumerate(groups) if cnt[g]]
    h.append(Line2D([], [], ls="", label=" "))
    for sv, mk in shape_map.items():
        if any(key(r) == sv for r in pts):
            h.append(Line2D([], [], ls="", marker=mk, ms=6.5, mfc=INK2, mec="white", label=sv))
    leg = ax.legend(handles=h, loc="upper left", bbox_to_anchor=(1.02, 1.0), fontsize=8.5, handletextpad=0.4,
                    borderaxespad=0, labelcolor=INK)
    leg.set_title(None)
    fig.text(0.09, 0.95, title, fontsize=12, fontweight="semibold", color=INK, ha="left", va="top")
    fig.text(0.09, 0.895, f"{len(pts)} designs, one point per chip (conference + journal versions counted once)",
             fontsize=8.5, color=INK2, ha="left", va="top")
    fig.text(0.09, 0.02, note, fontsize=7.8, color=INK2, ha="left", va="bottom", wrap=True)
    PLOTS.mkdir(exist_ok=True)
    for ext, kw in (("png", {"dpi": 200}), ("svg", {})):
        fig.savefig(PLOTS / f"{fname}.{ext}", facecolor="white", **kw)
    plt.close(fig)
    return fname


def trend_panels(plt, data, y, *, logy, title, ylabel, note, fname):
    """Small multiples: one panel per sheet, y vs year, shared y axis."""
    fig, axes = plt.subplots(1, 3, figsize=(9.6, 3.9), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.08, right=0.98, top=0.78, bottom=0.2, wspace=0.08)
    total = slow = 0
    for ax, s in zip(axes, W.DATA_SHEETS):
        pts = [r for r in data[s] if r["Primary"] == "Y" and num(r.get(y)) is not None and num(r.get("Year"))
               and (not logy or r[y] > 0)]
        slow += sum(map(is_slow, pts))
        pts = [r for r in pts if not is_slow(r)]
        total += len(pts)
        for vc, mk in VCLASS_MARK.items():
            sel = [r for r in pts if venue_class(r) == vc]
            if sel:
                ax.scatter([r["Year"] for r in sel], [r[y] for r in sel], s=34, marker=mk, zorder=3,
                           facecolors=LIGHT[0], edgecolors="white", linewidths=0.9)
        ax.set_title(f"{s}  ({len(pts)})", loc="left", fontsize=10, color=INK, fontweight="semibold")
        _fmt_axis(ax, "x", False, is_year=True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    _fmt_axis(axes[0], "y", logy)
    axes[0].set_ylabel(ylabel)
    axes[1].set_xlabel("Year")
    fig.text(0.08, 0.96, title, fontsize=12, fontweight="semibold", color=INK, ha="left", va="top")
    fig.text(0.08, 0.895, f"{total} designs; circle = ISSCC, square = JSSC, triangle = other conference, "
             "diamond = other journal",
             fontsize=8.5, color=INK2, ha="left", va="top")
    if slow:
        note += f"\n{slow} designs below 1 Gb/s not shown."
    fig.text(0.08, 0.02, note, fontsize=7.8, color=INK2, ha="left", va="bottom")
    for ext, kw in (("png", {"dpi": 200}), ("svg", {})):
        fig.savefig(PLOTS / f"{fname}.{ext}", facecolor="white", **kw)
    plt.close(fig)
    return fname


def best_to_date(rows, y, *, best, n=3, min_rate=0):
    """[(year, geometric mean of the n best IM/DD designs published up to that year)], one point per chip."""
    pts = sorted((r["Year"], r[y]) for r in rows
                 if r["Primary"] == "Y" and r.get("Link_type") in ("IM/DD", "IM/DD-WDM") and num(r.get(y))
                 and num(r.get("Year")) and (not min_rate or (num(r.get("Rate_Gbps")) or 0) >= min_rate))
    out = []
    for year in range(int(pts[0][0]), int(pts[-1][0]) + 1) if pts else []:
        top = sorted((v for yr, v in pts if yr <= year), reverse=best == "max")[:n]
        if len(top) == n:
            out.append((year, math.exp(sum(map(math.log, top)) / n)))
    return out


def trend_lines(plt, data, y, *, best, min_rate=0, title, sub, ylabel, note, fname):
    """Murmann-style trend: the best three designs to date, averaged, one line per sheet."""
    from matplotlib.ticker import FuncFormatter, LogLocator
    fig, ax = plt.subplots(figsize=(7.4, 4.5))
    fig.subplots_adjust(left=0.09, right=0.9, top=0.86, bottom=0.19)
    ends = []
    for s, col, mk in zip(W.DATA_SHEETS, LIGHT, "osD"):
        line = best_to_date(data[s], y, best=best, min_rate=min_rate)
        if line:
            xs, ys = zip(*line)
            ax.plot(xs, ys, color=col, lw=2, marker=mk, ms=6, mec="white", mew=0.9, zorder=3)
            ends.append([ys[-1], xs[-1], s])
    ax.set_yscale("log")
    fig.canvas.draw()
    last = None
    for v, yr, s in sorted(ends):                       # labels at least 13 px apart (100 dpi canvas)
        px = ax.transData.transform((yr, v))[1]
        at = px if last is None else max(px, last + 13)
        last = at
        ax.annotate(f"{s} {v:.0f}" if v >= 10 else f"{s} {v:.2g}", (yr, v), xytext=(8, (at - px) * 0.72),
                    textcoords="offset points", va="center", fontsize=9, color=INK)
    ax.yaxis.set_major_locator(LogLocator(base=10, subs=(1, 2, 5)))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.yaxis.set_minor_formatter(FuncFormatter(lambda v, _: ""))
    _fmt_axis(ax, "x", False, is_year=True)
    ax.set_xlabel("Year")
    ax.set_ylabel(ylabel)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.text(0.09, 0.95, title, fontsize=12, fontweight="semibold", color=INK, ha="left", va="top")
    fig.text(0.09, 0.895, sub, fontsize=8.5, color=INK2, ha="left", va="top")
    fig.text(0.09, 0.02, note, fontsize=7.8, color=INK2, ha="left", va="bottom")
    for ext, kw in (("png", {"dpi": 200}), ("svg", {})):
        fig.savefig(PLOTS / f"{fname}.{ext}", facecolor="white", **kw)
    plt.close(fig)
    return fname


def make_plots(data):
    plt = _plt()
    PLOTS.mkdir(exist_ok=True)
    for old in list(PLOTS.glob("*.png")) + list(PLOTS.glob("*.svg")):
        old.unlink()
    E_NOTE = "Energy as reported (else power / rate) for the blocks in Power_scope, which differ between papers."
    TX, RX, TRX = data["TX"], data["RX"], data["TRX"]
    out = [
        scatter(plt, "TX", TX, "Rate_Gbps", "Energy_calc_pJb", logx=True, logy=True, fname="tx_energy_vs_rate",
                title="Optical TX: energy per bit vs. lane rate", xlabel="Lane rate (Gb/s)",
                ylabel="TX energy (pJ/b)", note=E_NOTE),
        scatter(plt, "TX", TX, "Rate_Gbps", "Swing_Vppd", logx=True, logy=False, fname="tx_swing_vs_rate",
                title="Optical TX: output swing vs. lane rate", xlabel="Lane rate (Gb/s)",
                ylabel="Output swing (Vppd)", note="Differential peak-to-peak swing as reported; single-ended values noted in the Notes column."),
        scatter(plt, "TX", TX, "Rate_Gbps", "ER_dB", logx=True, logy=False, fname="tx_er_vs_rate",
                title="Optical TX: extinction ratio vs. lane rate", xlabel="Lane rate (Gb/s)",
                ylabel="Extinction ratio (dB)", note="Optical ER of the reported eye; modulator, laser and bias conditions differ between papers."),
        scatter(plt, "RX", RX, "Rate_Gbps", "Energy_calc_pJb", logx=True, logy=True, fname="rx_energy_vs_rate",
                title="Optical RX: energy per bit vs. lane rate", xlabel="Lane rate (Gb/s)",
                ylabel="RX energy (pJ/b)", note=E_NOTE),
        scatter(plt, "RX", RX, "Rate_Gbps", "Sens_dBm", logx=True, logy=False, fname="rx_sensitivity_vs_rate",
                shape=("Sens_type", {"OMA": "o", "Avg": "D", "Not stated": "X"}),
                title="Optical RX: sensitivity vs. lane rate", xlabel="Lane rate (Gb/s)",
                ylabel="Sensitivity (dBm)", note="Sensitivity at each paper's BER target (1e-12 ... 2.4e-4, see Sens_BER); OMA and average power are not interchangeable."),
        scatter(plt, "RX", [r for r in RX if r.get("RX_scope") in ("TIA", "AFE")], "BW_GHz", "IRN_uArms",
                logx=True, logy=True, fname="rx_irn_vs_bw",
                title="TIA / AFE: input-referred noise vs. bandwidth", xlabel="Bandwidth (GHz)",
                ylabel="Integrated IRN (µArms)", note="Input-referred noise current integrated over the reported bandwidth; PD capacitance differs (Cpd_fF)."),
        scatter(plt, "RX", RX, "Rate_Gbps", "FoM_TIA", logx=True, logy=True, fname="rx_tia_fom_vs_rate",
                title="TIA / AFE: gain-bandwidth per power vs. lane rate", xlabel="Lane rate (Gb/s)",
                ylabel="Zt × BW / P (Ω·GHz/mW)", note="FoM_TIA = 10^(Zt/20) x BW / Power; computed only where all three are reported for a TIA or AFE."),
        scatter(plt, "TRX", TRX, "Rate_Gbps", "Energy_calc_pJb", logx=True, logy=True, fname="trx_energy_vs_rate",
                title="Optical links / TRX: energy per bit vs. lane rate", xlabel="Lane rate (Gb/s)",
                ylabel="Link energy (pJ/b)", note=E_NOTE),
        scatter(plt, "TRX", TRX, "Year", "Agg_Gbps", logx=False, logy=True, fname="trx_throughput_vs_year",
                title="Optical links / TRX: aggregate throughput vs. year", xlabel="Year",
                ylabel="Aggregate throughput (Gb/s)", note="All lanes / wavelengths of the chip or link."),
        trend_panels(plt, data, "Energy_calc_pJb", logy=True, fname="energy_vs_year",
                     title="Energy per bit vs. year", ylabel="Energy (pJ/b)", note=E_NOTE),
        trend_panels(plt, data, "Rate_Gbps", logy=True, fname="lane_rate_vs_year",
                     title="Lane rate vs. year", ylabel="Lane rate (Gb/s)",
                     note="Coherent rows: raw rate per I/Q tributary (TIA, driver) or per wavelength (TRX)."),
        trend_lines(plt, data, "Rate_Gbps", best="max", fname="lane_rate_trend",
                    title="Lane rate trend", ylabel="Lane rate (Gb/s)",
                    sub="Geometric mean of the three fastest IM/DD designs to date, one per chip",
                    note="Coherent designs are left out because their rates are given per tributary or per wavelength."),
        trend_lines(plt, data, "Energy_calc_pJb", best="min", min_rate=25, fname="energy_trend",
                    title="Energy trend at 25 Gb/s per lane and above", ylabel="Energy (pJ/b)",
                    sub="Geometric mean of the three lowest-energy IM/DD designs to date, one per chip",
                    note="Energy as reported for the blocks in Power_scope, which differ between papers."),
    ]
    return [o for o in out if o]


# ----------------------------------------------------------------------------------- dashboard
AXES = {  # key, label, default log
    "_common": [("Year", "Year", False), ("Rate_Gbps", "Lane rate (Gb/s)", True),
                ("Energy_calc_pJb", "Energy (pJ/b)", True), ("Power_mW", "Power (mW)", True),
                ("Node_nm", "Process node (nm)", True), ("Area_mm2", "Area (mm²)", True),
                ("Baud_GBd", "Symbol rate (GBd)", True)],
    "TX": [("Swing_Vppd", "Output swing (Vppd)", False), ("BW_GHz", "Bandwidth (GHz)", True),
           ("ER_dB", "Extinction ratio (dB)", False), ("OMA_dBm", "OMA (dBm)", False),
           ("TDECQ_dB", "TDECQ (dB)", False), ("EO_BW_GHz", "E/O bandwidth (GHz)", True),
           ("Gain_dB", "Gain (dB)", False), ("THD_pct", "THD (%)", True), ("Pout_dBm", "Optical output (dBm)", False),
           ("Jitter_rms_ps", "RMS jitter (ps)", True), ("Imod_mApp", "Modulation current (mApp)", True)],
    "RX": [("Sens_dBm", "Sensitivity (dBm)", False), ("BW_GHz", "Bandwidth (GHz)", True),
           ("Zt_dBOhm", "Transimpedance (dBΩ)", False), ("IRN_uArms", "IRN (µArms)", True),
           ("IRN_pA_rtHz", "IRN density (pA/√Hz)", True), ("Cpd_fF", "PD capacitance (fF)", True),
           ("FoM_TIA", "Zt × BW / P (Ω·GHz/mW)", True), ("OE_BW_GHz", "O/E bandwidth (GHz)", True),
           ("Overload_dBm", "Overload (dBm)", False), ("Imax_mApp", "Max. input current (mApp)", True),
           ("DR_dB", "Dynamic range (dB)", False), ("THD_pct", "THD (%)", True), ("GDV_ps", "Group-delay variation (ps)", True),
           ("Jitter_rms_ps", "RMS jitter (ps)", True), ("Gain_range_dB", "Gain range (dB)", False)],
    "TRX": [("Agg_Gbps", "Aggregate throughput (Gb/s)", True), ("Sens_dBm", "Sensitivity (dBm)", False),
            ("TX_pJb", "TX energy (pJ/b)", True), ("RX_pJb", "RX energy (pJ/b)", True),
            ("Lanes", "Lanes", True), ("WDM_ch", "Wavelengths per fiber", False),
            ("Shoreline_Gbps_mm", "Shoreline density (Gb/s/mm)", True), ("Areal_Gbps_mm2", "Areal density (Gb/s/mm²)", True),
            ("Tuning_pJb", "Tuning energy (pJ/b)", True), ("Laser_dBm", "Laser power per wavelength (dBm)", False),
            ("Link_margin_dB", "Link margin (dB)", False), ("Ch_loss_dB", "Channel loss (dB)", False),
            ("TX_Swing_Vppd", "TX driver swing (Vppd)", False), ("TX_BW_GHz", "TX bandwidth (GHz)", True),
            ("RX_Zt_dBOhm", "RX transimpedance (dBΩ)", False), ("RX_BW_GHz", "RX bandwidth (GHz)", True),
            ("RX_IRN_uArms", "RX IRN (µArms)", True), ("RX_IRN_pA_rtHz", "RX IRN density (pA/√Hz)", True),
            ("RX_Cpd_fF", "RX PD capacitance (fF)", True)],
}
TABLE = {
    "TX": ["Year", "Venue", "ID", "Title", "Group", "TX_scope", "Modulation", "Rate_Gbps", "Energy_calc_pJb",
           "Swing_Vppd", "ER_dB", "Power_scope"],
    "RX": ["Year", "Venue", "ID", "Title", "Group", "PD", "Modulation", "Rate_Gbps", "Energy_calc_pJb",
           "Zt_dBOhm", "BW_GHz", "IRN_uArms", "Sens_dBm", "Sens_type"],
    "TRX": ["Year", "Venue", "ID", "Title", "Platform", "Modulation", "Rate_Gbps", "Lanes", "Agg_Gbps",
            "Energy_calc_pJb", "Sens_dBm", "Laser_incl", "Power_scope"],
    "ALL": ["Year", "Venue", "ID", "Type", "Title", "Group", "Link_type", "Modulation", "Rate_Gbps", "Energy_calc_pJb",
            "Power_scope"],
}


def make_dashboard(data, screening, plots, n_warn):
    DOCS.mkdir(exist_ok=True)
    units = {c[0]: c[1] for s in W.DATA_SHEETS for c in S.SHEETS[s]}
    units.update({"Energy_calc_pJb": "pJ/b", "FoM_TIA": "Ohm*GHz/mW"})
    cols = {s: S.columns(s) + DERIVED_COLS[s] for s in W.DATA_SHEETS}
    payload = {
        "rows": {s: [{k: r.get(k, "") for k in cols[s] if r.get(k, "") != ""} for r in data[s]] for s in W.DATA_SHEETS},
        "axes": {s: AXES["_common"] + AXES[s] for s in W.DATA_SHEETS},
        "table": TABLE, "cols": cols, "units": units, "groups": GROUPS, "names": SHEET_NAME,
        "light": LIGHT, "dark": DARK, "venues": S.VENUES, "journals": sorted(S.JOURNALS),
        "meta": {"built": dt.date.today().isoformat(),
                 "screen": dict(Counter(r.get("Decision") for r in screening)),
                 "warnings": n_warn, "plots": plots},
    }
    blob = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    # Inline the sources (HTML, CSS, the main script and the design-space script) so the dashboard also works from disk.
    source = Path(__file__).resolve().parent
    html = (source / "dashboard.html").read_text(encoding="utf-8")
    js = "\n".join((source / f).read_text(encoding="utf-8") for f in ("dashboard.js", "dashboard_space.js"))
    html = html.replace("__CSS__", (source / "dashboard.css").read_text(encoding="utf-8")).replace("__JS__", js + "\nstart();")
    (DOCS / "index.html").write_text(html.replace("__PAYLOAD__", blob), encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-plots", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args(argv)
    data = {s: W.read_sheet(s) for s in W.DATA_SHEETS}
    screening = W.read_sheet("Screening")
    err, warn = V.check(data)
    for e in err:
        print("ERROR  ", e)
    print(f"validate: {len(err)} errors, {len(warn)} warnings (python scripts/validate.py lists them)")
    if err and not a.force:
        sys.exit("Fix the errors (or use --force); nothing was written.")
    derive(data)
    write_csvs(data, screening)
    plots = sorted(f.stem for f in PLOTS.glob("*.png")) if a.no_plots else make_plots(data)
    make_dashboard(data, screening, plots, len(warn))
    for s in W.DATA_SHEETS:
        n = len(data[s])
        p = sum(r["Primary"] == "Y" for r in data[s])
        print(f"{s:3s}: {n} rows ({p} distinct chips) -> data/{CSV_NAMES[s]}")
    print(f"plots: {len(plots)} figures -> plots/ (png + svg)" + (" [kept, not redrawn]" if a.no_plots else ""))
    print("dashboard -> docs/index.html")


if __name__ == "__main__":
    main()
