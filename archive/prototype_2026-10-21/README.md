# Optical Transceiver Performance Survey — Starter

A **Murmann ADC Survey-inspired**, auditable performance database for high-speed optical **TX, RX and TRX** implementations, initially focused on **IEEE JSSC**.

This is a **preliminary 2000–2026 JSSC literature screen with a selectively checked performance subset**. It is prepared for human review, not a claim of exhaustive coverage or a substitute for original measurement sections.

## Open the files

- `docs/index.html` — self-contained, searchable **offline interactive dashboard** with **RX / TX / TRX tabs**, independently selectable X and Y metrics, energy-scope and modulation filters, and filtered CSV export; no server or JavaScript dependencies.
- `xls/OpticalTransceiverSurvey_待补充.xlsx` — Excel workbook with **Overview, Optical RX, Optical TX, Optical TRX, Field Guide, 文献待核查**; all paper/performance rows are newest first.
- `data/receiver_survey.csv`, `data/transmitter_survey.csv`, `data/transceiver_survey.csv` — canonical evidence-backed sources.
- `data/literature_review.csv` — 179 DOI-unique papers/candidates, publication metadata, title/measurement claims, sources, pending checks, and separate human review fields.
- `data/literature_screening.csv`, `data/search_manifest.json` — all 519 keyword hits with screening decisions and reproducible search parameters.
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

## 2026 → 2000 first pass

As of **2026-10-21**, `文献待核查` contains **179 papers/candidates: 138 core, 9 requiring system-scope review, and 32 related components/platforms**. All start with human status **待人工检查**. The evidence status describes only what was checked during collection; it does not mark the human review complete.

| Journal year | Core | Scope review | Related | Total |
| --- | ---: | ---: | ---: | ---: |
| 2026 | 11 | 1 | 0 | 12 |
| 2025 | 3 | 1 | 1 | 5 |
| 2024 | 7 | 0 | 0 | 7 |
| 2023 | 5 | 0 | 1 | 6 |
| 2022 | 7 | 0 | 0 | 7 |
| 2021 | 3 | 0 | 2 | 5 |
| 2020 | 6 | 0 | 1 | 7 |
| 2019 | 8 | 1 | 1 | 10 |
| 2018 | 6 | 0 | 0 | 6 |
| 2017 | 5 | 1 | 0 | 6 |
| 2016 | 9 | 0 | 3 | 12 |
| 2015 | 6 | 0 | 0 | 6 |
| 2014 | 5 | 0 | 0 | 5 |
| 2013 | 3 | 0 | 0 | 3 |
| 2012 | 5 | 0 | 1 | 6 |
| 2011 | 2 | 0 | 1 | 3 |
| 2010 | 1 | 0 | 1 | 2 |
| 2009 | 4 | 0 | 0 | 4 |
| 2008 | 4 | 0 | 1 | 5 |
| 2007 | 2 | 3 | 1 | 6 |
| 2006 | 4 | 1 | 0 | 5 |
| 2005 | 6 | 0 | 2 | 8 |
| 2004 | 8 | 0 | 3 | 11 |
| 2003 | 5 | 0 | 4 | 9 |
| 2002 | 3 | 0 | 5 | 8 |
| 2001 | 6 | 1 | 3 | 10 |
| 2000 | 4 | 0 | 1 | 5 |

The three category tables now include **all 179 DOI-unique papers**, with **RX 116 / TX 73 / TRX 41 = 230 category rows**. A paper can appear in multiple categories. **36 rows from 29 papers** already have some performance data; **194 rows** are pending entries with blank numeric performance cells for manual input. Components/platforms retain their scope labels. Publication notices remain flagged and have no benchmark data.

Each category table ends with `record_type`, `scope`, `pending_checks`, `reported_performance`, `manual_review_status`, `manual_review_notes` and `publisher_url`. Yellow status/comment cells are editable in Excel. Reported/title claims remain text leads, not validated numeric measurements. The DOI-unique literature index is retained for cross-reference. Plots skip rows missing the selected numeric metrics.

In Excel, open **文献待核查** and use the yellow **C column** for manual status and **G column** for comments. Filter by year, category or scope. Each row retains DOI, authors, journal volume/issue, online date, source links, performance IDs and pending checks. Two 2026 Early Access papers lack volume/issue assignment and are provisional. See the [search protocol](docs/search_protocol.md) and [curation log](docs/curation_log.md).

**Keep a copy of the manually reviewed workbook.** CSVs are the source used for generated outputs; `scripts/build.py` does not import Excel edits or regenerate the workbook. Transfer reviewed corrections to the matching DOI/ID in CSV before any future workbook regeneration.

## How to expand

Use IEEE Xplore's JSSC filter and search for `optical transmitter`, `optical receiver`, `modulator driver`, `VCSEL driver`, `silicon photonic`, `transimpedance amplifier`. Export IEEE CSV metadata; run the import helper; manually curate measured data against the papers. For each row: keep DOI/source URL, notes, scope, measurement conditions and a verification status. All plots are regenerated from the CSV files. This avoids the fragile workflow of manually updating a website whenever a paper is added.

For receiver sensitivity, populate either `sensitivity_ber` or `sensitivity_ser` according to the source's error metric. Never relabel a symbol-error-rate threshold as a bit-error-rate threshold. Excel is a synchronized snapshot; `scripts/build.py` currently rebuilds only HTML and plots.

## Attribution

Inspired by [B. Murmann, ADC Performance Survey](https://github.com/bmurmann/ADC-survey). Independent, unaffiliated project. Copyright of cited works belongs to original authors/publishers; this repository **does not redistribute IEEE PDFs**.
