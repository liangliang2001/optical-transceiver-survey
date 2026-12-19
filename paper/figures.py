"""Draw the figures of the paper from data/*.csv (run scripts/build.py first).

    python paper/figures.py        # writes paper/fig_*.pdf

IEEE style: Times, 8 pt, single column (3.5 in), boxed axes with inward ticks.
"""
import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, LogLocator, NullFormatter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import build as B  # noqa: E402

TEXT = {"ID", "Primary", "Link_type", "Group", "Venue", "Modulation"}
plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "Times", "STIXGeneral", "DejaVu Serif"],
    "mathtext.fontset": "stix", "font.size": 8, "axes.linewidth": 0.6, "axes.labelsize": 8, "legend.fontsize": 7,
    "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.minor.width": 0.4, "ytick.minor.width": 0.4,
    "xtick.labelsize": 8, "ytick.labelsize": 8, "pdf.fonttype": 42, "axes.grid": True, "grid.color": "#e2e2e2",
    "grid.linewidth": 0.4, "axes.axisbelow": True,
})


def load():
    def value(k, v):
        if k in TEXT:
            return v
        try:
            return float(v)
        except ValueError:
            return v
    out = {}
    for s, name in B.CSV_NAMES.items():
        with (B.DATA / name).open(encoding="utf-8-sig") as f:
            out[s] = [{k: value(k, v) for k, v in r.items()} for r in csv.DictReader(f)]
    return out


def plain_log(axis, subs):
    axis.set_major_locator(LogLocator(base=10, subs=subs))
    axis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    axis.set_minor_formatter(NullFormatter())


def save(fig, name):
    fig.savefig(HERE / f"{name}.pdf", bbox_inches="tight", pad_inches=0.02, metadata={"CreationDate": None})
    plt.close(fig)


def trends(data):
    fig, axes = plt.subplots(2, 1, figsize=(3.45, 3.7), sharex=True)
    fig.subplots_adjust(hspace=0.08)
    for ax, (y, best, lo, label, tag) in zip(axes, [
            ("Rate_Gbps", "max", 0, "Lane rate (Gb/s)", "(a)"),
            ("Energy_calc_pJb", "min", 25, "Energy (pJ/b)", "(b)")]):
        for s, col, mk in zip(("TX", "RX", "TRX"), B.LIGHT, "osD"):
            xs, ys = zip(*B.best_to_date(data[s], y, best=best, min_rate=lo))
            ax.plot(xs, ys, color=col, lw=1.1, marker=mk, ms=3.6, mec="white", mew=0.4, label=s)
        ax.set_yscale("log")
        plain_log(ax.yaxis, (1, 2, 5) if lo == 0 else (1,))
        ax.set_ylabel(label)
        ax.text(0.02, 0.95, tag, transform=ax.transAxes, va="top")
    axes[0].legend(loc="lower right", frameon=False, ncol=3, handlelength=1.6, columnspacing=1.0)
    axes[1].set_xlabel("Year")
    save(fig, "fig_trends")


def energy(data):
    fig, axes = plt.subplots(3, 1, figsize=(3.45, 6.1), sharex=True)
    fig.subplots_adjust(hspace=0.07)
    for ax, s, tag in zip(axes, ("TX", "RX", "TRX"), "abc"):
        rows = [r for r in data[s] if r["Primary"] == "Y" and B.num(r["Energy_calc_pJb"]) and B.num(r["Rate_Gbps"])
                and r["Rate_Gbps"] >= 1]
        handles = []
        for g, col, mk in zip(B.GROUPS[s], B.LIGHT, "osD^"):
            sel = [r for r in rows if r["Group"] == g]
            if sel:
                ax.scatter([r["Rate_Gbps"] for r in sel], [r["Energy_calc_pJb"] for r in sel], s=13, marker=mk,
                           facecolors=col, edgecolors="white", linewidths=0.35, zorder=3)
                name = g.replace("Full RX (CDR, EQ, ADC)", "Full RX")
                handles.append(Line2D([], [], ls="", marker=mk, ms=4, mfc=col, mec="white", mew=0.35,
                                      label=f"{name} ({len(sel)})"))
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlim(0.85, 700)
        ax.set_ylim(0.02, 3000)
        plain_log(ax.xaxis, (1, 2, 5))
        plain_log(ax.yaxis, (1,))
        ax.set_ylabel(f"{s} energy (pJ/b)")
        ax.legend(handles=handles, loc="upper right", ncol=2, frameon=False, handletextpad=0.1, columnspacing=0.8,
                  borderaxespad=0.2, labelspacing=0.25)
        ax.text(0.02, 0.05, f"({tag})", transform=ax.transAxes, va="bottom")
    axes[-1].set_xlabel("Lane rate (Gb/s)")
    save(fig, "fig_energy")


if __name__ == "__main__":
    d = load()
    trends(d)
    energy(d)
    print("figures -> paper/fig_trends.pdf, fig_energy.pdf")
