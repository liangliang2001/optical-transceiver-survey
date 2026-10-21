# Optical Transceiver Performance Survey — Starter

A **Murmann ADC Survey-inspired**, auditable performance database for high-speed optical **TX, RX and TRX** implementations, initially focused on **IEEE JSSC**.

This is a _working prototype with a deliberately small evidence-checked sample_, not a comprehensive JSSC dataset and not a replacement for reading original measurement sections.

## Open the files

- `docs/index.html` — self-contained, searchable **offline interactive dashboard** with **RX / TX / TRX tabs**, independently selectable X and Y metrics, energy-scope and modulation filters, and filtered CSV export; no server or JavaScript dependencies.
- `xls/OpticalTransceiverSurvey.xlsx` — Excel workbook with **Overview, Optical RX, Optical TX, Optical TRX, Field Guide**.
- `data/receiver_survey.csv`, `data/transmitter_survey.csv`, `data/transceiver_survey.csv` — canonical evidence-backed sources.
- `data/field_dictionary.csv` — measurement definitions and fair-comparison reminders.
- `plots/` — static PNG and vector SVG examples.
- `scripts/validate.py` — quality checks with required metadata, qualifiers, DOI checks **within each domain**, measurement-scope validation.
- `scripts/build.py` — regenerate offline dashboard and plots from the canonical CSV.
- `scripts/import_ieee_csv.py` — prepare candidate rows from a user-exported IEEE Xplore CSV. It imports **metadata only**, not made-up performance values.

## Quick start

```bash
python scripts/validate.py
python scripts/build.py
```

Python 3.9+ required. Install `matplotlib` to regenerate static plots (`pip install matplotlib`); the dashboard itself needs only Python standard library to build and any modern browser to view.

To publish on GitHub Pages, use `Settings → Pages`, deploy from `main /docs` after committing generated `docs/index.html`. Included GitHub Actions validates/builds artifacts but **does not push generated outputs**.

## Data philosophy

1. **TX and RX should be measured separately**: The TX database includes **driver architecture, MZM/MRM/VCSEL modulator type, output voltage swing, optical ER, TDECQ, energy and equalization**; the RX database includes **TIA architecture, BW, transimpedance gain, input referred noise, sensitivity, BER, and receiver energy**.
2. **Complete optical TRX has its own entries**: `per_lane_rate_gbps` in the TRX dataset is the tested full-link per-lane rate. TX-only maximum rate and RX-only rate are different fields. A `0.9 pJ/bit` TRX result cannot be relabeled as TX-only or RX-only efficiency.
3. **A shared DOI is expected across domains**: The 2024 SiPh chipset paper appears in RX, TX, and TRX views. The 2026 VCSEL optical engine paper also appears in all three. DOI duplicates _within the same view_ are currently disallowed (extend with per-implementation variants when needed).
4. **Power scope matters**: A driver-only, TX-electronics-only, optical-TX, or complete-TRX energy figure does not represent the same block. For ring-based systems, explicitly state whether laser, heater/thermal loop and photonics were included.
5. **Do not mix optical and electrical quality metrics**: TX electrical driver swing (Vpp) is not optical OMA (dBm); ER, TDECQ, RLM and BER cannot be substituted for each other. Record the test conditions and lower/upper bounds (`>` / `<`) instead of silently converting them to exact values.
6. **Missing means unknown**, not zero or worse than other papers. The original seed records are abstract-checked. New records may have cited measurement sections checked; read `evidence_level`, `review_status` and notes for the actual audit scope. A complete paper audit is required for publication-quality benchmarking.
7. **JSSC publication year** is the journal volume year, which can differ from the first online publication date.

## Starter records and grounded sources

As of **2026-10-21**, the working sample contains **RX = 7**, **TX = 5**, **TRX = 3** entries, representing **10 unique DOI papers**. The [curation log](docs/curation_log.md) documents the first expansion batch, source locations and pending checks. TX examples include:

- JSSC 2020 — 50-Gb/s PAM4 SiPh MZM TX with digital-assisted distributed driver and CDR, `10.1109/JSSC.2020.2967560` ([IEEE](https://ieeexplore.ieee.org/document/8974442/)).
- JSSC 2022 — 4×112-Gb/s MRM WDM TX with photocurrent-based thermal control, `10.1109/JSSC.2021.3134221` ([IEEE](https://ieeexplore.ieee.org/document/9661443/)).
- JSSC 2023 — 100-Gb/s segmented MOSCAP TX, `10.1109/JSSC.2022.3210906` ([IEEE](https://ieeexplore.ieee.org/document/9938431/)); electronics-only energy and external optical amplification are recorded explicitly.
- JSSC 2024 — 4×112-Gb/s SiPh TX/RX chipsets, `10.1109/JSSC.2024.3435378` ([IEEE](https://ieeexplore.ieee.org/document/10633778)).
- JSSC 2026 — VCSEL optical engine with 128-Gb/s TX-only / 108-Gb/s full TRX, `10.1109/JSSC.2025.3607311` ([IEEE](https://ieeexplore.ieee.org/document/11165151/)).

## How to expand

Use IEEE Xplore's JSSC filter and search for `optical transmitter`, `optical receiver`, `modulator driver`, `VCSEL driver`, `silicon photonic`, `transimpedance amplifier`. Export IEEE CSV metadata; run the import helper; manually curate measured data against the papers. For each row: keep DOI/source URL, notes, scope, measurement conditions and a verification status. All plots are regenerated from the CSV files. This avoids the fragile workflow of manually updating a website whenever a paper is added.

For receiver sensitivity, populate either `sensitivity_ber` or `sensitivity_ser` according to the source's error metric. Never relabel a symbol-error-rate threshold as a bit-error-rate threshold. Excel is a synchronized snapshot; `scripts/build.py` currently rebuilds only HTML and plots.

## Attribution

Inspired by [B. Murmann, ADC Performance Survey](https://github.com/bmurmann/ADC-survey). Independent, unaffiliated project. Copyright of cited works belongs to original authors/publishers; this repository **does not redistribute IEEE PDFs**.
