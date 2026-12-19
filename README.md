# Optical Transceiver Performance Survey

A performance survey of optical **transmitters (TX)**, **receivers (RX)** and complete **links / transceivers (TRX)**, in the style of
[B. Murmann's ADC Performance Survey](https://github.com/bmurmann/ADC-survey): one row per published design point, numbers taken
from the papers, and scatter plots that put every design on the same axes.

Optical links are more varied than ADCs (VCSEL, ring, MZM/EAM, coherent, PON burst mode, free-space/visible light), so there is no
single figure of merit. Every row instead says **which blocks its power covers** (`Power_scope`, `Laser_incl`, `Tuning_incl`) and
**how good its evidence is** (`Evidence`), and the plots are grouped by device or receiver scope.

| | Rows | Distinct chips | Full-text rows | Abstract-level |
|---|---:|---:|---:|---:|
| TX: drivers and optical transmitters | 263 | 225 | 259 | 4 |
| RX: TIAs, front-ends, receivers | 385 | 331 | 382 | 3 |
| TRX: complete links and transceivers | 148 | 122 | 146 | 2 |

The [master workbook](xls/OpticalSurvey.xlsx) contains **796 design points from 768 papers**.
Tick RFIC and IEDM in the dashboard's Venue filter ([direct link](https://liangliang2001.github.io/optical-transceiver-survey/#venue=RFIC&venue=IEDM)) to see the 30 points added in [batch 25](docs/curation_log.md).
The [literature list](data/verification/batch25_literature.csv) links to 29 included papers and 61 related papers.

## Plots and paper

- **[Plots with explanations](plots/README.md)**: trends, transmitters, receivers and links, in the style of Murmann's plots page.
- **[Short paper (PDF)](paper/optical_transceiver_survey.pdf)**: what the survey contains, how the values were checked and what they show.
- **[Interactive dashboard](https://liangliang2001.github.io/optical-transceiver-survey/)**: choose any two metrics and filter the designs, in the browser. To use it offline, download
  the repository and open `docs/index.html`.

For use in publications and presentations, please cite:

```
@misc{optical_transceiver_survey,
   author = {Liang Zhao},
   title = {{Optical Transceiver Performance Survey 2000-2026}},
   note = {[Online]. Available: \url{https://github.com/liangliang2001/optical-transceiver-survey}}
}
```

## Coverage

- **Full text** covers 787 rows, including the ISSCC and JSSC entries. Batch 28 read 334 of them from PDFs supplied
  locally (A-SSCC, BCICTS, CICC, ECOC, ESSCIRC, IEDM, JLT, PTL, RFIC, SSCL, TCAS-I, TCAS-II, TMTT and VLSI), batch 33
  four more, batch 38 another 96 (OFC, MWTL and JSSC) and batch 39 three (OFC 2024). The [numeric report](data/verification/crosscheck.csv) covers
  783 rows, and every value in them is located in its source under the checker's rules. The other four rows have no
  eligible numeric fields.
- **Abstracts** supply nine rows from nine ECOC papers (2007-2026) that cannot be obtained.
  The [inventory](data/verification/fulltext_inventory.csv) tracks the 526 original rows and 43 later ones.
- **Download list.** [needs_full_text.md](data/verification/needs_full_text.md) is empty: every paper that can be
  obtained has its PDF on this computer. The nine ECOC papers are marked `No access` in the inventory and listed there
  for reference only. `python scripts/needs_fulltext.py` refreshes the list after searching `Full_Papers/`,
  `.codex-work/` and any folder given with `--pdf-dir` (remembered for later runs).
- **Downloaded PDFs (batch 38).** 277 PDFs were added to `Full_Papers/` (79 ISSCC, 107 JSSC, 25 MWTL and 66 OFC). 95 of
  them replace abstracts with full-text values. The other 182 belong to ISSCC and JSSC papers that had been read from the
  text databases; they filled blanks and settled the values that only appear in figures and tables.
- **Batch 29 (restore).** A check of every workbook backup against the current workbook found one paper and two design
  points missing. `JSSC2020_Liao` (50 Gb/s PAM4 silicon-photonic transmitter) had been in the October prototype; the JSSC
  text database files it inside another paper's document, so it is now read from those pages and linked to
  `RFIC2019_Liao`. `OFC2025_Parvizi-b` and `-c` were dropped on 2026-12-11 without a log entry and are back. See the
  [curation log](docs/curation_log.md).
- **JSSC Early Access (batch 30).** A Crossref pass over JSSC from January 2025 (1,148 articles, 138 in Early Access)
  found four in-scope Early Access papers that had not been screened: `JSSC2026_Chowdhury` (journal version of
  `ISSCC2026_23.5`), `JSSC2026_Xu`, `JSSC2026_Cai` and `JSSC2026_Selim`. They were first read from their abstracts and
  in full in batch 38; 23 other title hits are recorded in [screen30](data/curation/screen30_jssc_2025_2026.csv).
- **Other journals' Early Access (batch 31).** The same pass over SSCL, OJSSCS, TCAS-II, JLT, TMTT, MWTL and PTL from
  January 2025 (8,403 articles) found nothing unscreened except in MWTL, which the venue discovery had never covered.
  Nine MWTL letters are added from their abstracts: eight TIAs and optical receivers (`MWTL2026_Chen`, `MWTL2025_Zhong`,
  `MWTL2025_Chen`, `MWTL2025_Su`, `MWTL2026_Wu`, `MWTL2026_Li`, `MWTL2026_Chien`, `MWTL2026_Zhou`) and NTT's AMUX-based
  IQ modulator `MWTL2025_Nagatani`. 35 other candidates are recorded in
  [screen31](data/curation/screen31_journals_2025_2026.csv).
- **MWTL before 2025 (batch 32).** MWTL's earlier volumes, published as Microwave and Wireless Components Letters
  (2001-2022) and Microwave and Guided Wave Letters (2000), are entered as venue MWTL. A Crossref pass over 2000-2024
  (7,901 articles) gave 154 title hits, none screened before. 16 papers (17 rows) are added from their abstracts: 11 TIAs
  and receivers from 2001 to 2024, and five modulator drivers (`MWTL2003_Radisic` to `MWTL2022_Hersent`). 6 are
  `related` and 132 excluded, mostly microwave photonics ([screen32](data/curation/screen32_mwcl_mwtl_2000_2024.csv)).
  MWTL is now in the venue discovery.
- **New local PDFs (batch 33).** The four PDFs added to `Full_Papers/` are read: `TCASI2026_Li` is now full text, with
  its 50 Gb/s NRZ point as `TCASI2026_Li-b`, and `JLT2016_Che` is upgraded from its abstract. The file supplied for
  `ESSCIRC2019_Bozorgi` is the SSCL letter presented at ESSCIRC 2019, so that row now carries the SSCL values.
  `VLSI2023_Chang` is re-keyed from its web copy to the local IEEE PDF.
- **Affiliations (batch 34).** 526 of the 566 rows without an affiliation now name the first author's institution from
  OpenAlex, checked against the row's first-author surname. 40 rows have no institution in OpenAlex.
- **Same-chip links (batch 35).** A scan of titles, first authors and values over all rows found 15 conference and
  journal versions of the same chip that were not linked, for example `JSSC2018_Ozkaya` and `VLSI2017_Cevrero`,
  `TMTT2026_Liu` and `RFIC2025_Liu`, and `JSSC2025_Qi` and `ASSCC2024_Ma`. Two wrong links are corrected.
  `JSSC2018_Ozkaya` had been linked to the ISSCC 2018 burst-mode receiver. `JSSC2020_Diels` (28 nm) had been linked to
  the 40 nm ESSCIRC 2018 receiver, which now has its own row, `JSSC2020_Diels-b`.
- **Open cross-check items (batch 36).** The ten batch-19 rows read from locally supplied published reference PDFs
  now have inventory and check records. The hand-entered `JSSC2026_Krishnamurthy` GDV and `JSSC2002_Kishine` output
  swing are checked against their archived PDFs.
- **RFIC and IEDM** cover a [2007–2026 search window](data/verification/batch25_coverage.csv).
  The [IEDM 2026 program](data/candidates/iedm2026_program.csv) lists three scheduled contributions separately pending publication.
- **Optics and compound-semiconductor venues:** 186 papers from OFC, ECOC, IEEE Photonics Technology Letters and BCICTS
  (2006-2026), found through Crossref with electronic-circuit keywords and read from their abstracts (batch 20; 1,338 candidates
  screened, 108 kept as `related`). Three OFC papers and one IEEE MWTL letter whose PDFs were supplied locally are read in full
  (batch 19).
- **Extended specs (TX: load, gain, THD, E/O bandwidth, RLM, output power, laser currents, jitter; RX: TIA topology, responsivity,
  gain range, O/E bandwidth, overload, maximum input current, dynamic range, THD, group-delay variation, output swing, jitter;
  TRX: channel spacing, shoreline / areal density, tuning energy, ER/OMA, laser power, link margin, channel loss, clocking, FEC,
  latency; all sheets: supply voltage, symbol rate, Table_checked).** Filled where the paper text states them (batch 18) and
  from the comparison tables of the papers read in full (batch 19). Most cells are still blank: the ISSCC and JSSC comparison
  tables are images that the local text databases do not contain, so reading them needs the PDFs.
- **TRX front ends (batch 37).** `TX_Swing_Vppd`, `TX_BW_GHz`, `RX_Zt_dBOhm`, `RX_BW_GHz`, `RX_IRN_uArms`,
  `RX_IRN_pA_rtHz` and `RX_Cpd_fF` hold the driver and TIA numbers a transceiver paper gives for its own TX and RX sides,
  read from the same pages as the rest of the row: 200 values in 86 of the 121 full-text TRX rows, every one located by
  `crosscheck.py`. They are measured unless Notes say simulated or design; bounds (e.g. above 53 GHz) are marked in Notes.
  Bandwidths are electrical unless Notes say E/O or O/E. All seven are plot axes on the dashboard's TRX tab.

## Files

| Path | What it is |
|---|---|
| `xls/OpticalSurvey.xlsx` | **The master.** Sheets TX, RX, TRX (data), Screening (every keyword hit with include / related / exclude and reason), Fields (column definitions), README. Every DOI cell links to the paper. Edit this file. |
| `docs/index.html` | Offline dashboard: pick any two metrics; filter by link type, group, venue and modulation (tick any subset) and years; venue statistics beside the plot (design points per venue split into TX, RX and TRX, papers and year span; select a venue to filter); plot TX, RX and TRX separately or together ("All" tab, coloured by type); hover for details; click a point to hide it, open its paper or jump to its table row (hidden points are listed under the plot and remembered in the browser); drag across the plot to zoom (double-click or Reset zoom to return); draw the best-in-class frontier (record line when X is Year); label points by ID; Copy link saves the tab, axes, filters and zoom in the address (`#s=TX&x=...`); Download figure saves the current view in IEEE style (Times, 8 pt, boxed axes with inward ticks; single column 3.5 in or double column 7.16 in) as vector PDF, editable SVG or 600 dpi PNG; expand a row to see every field; download the filtered CSV. |
| `docs/index.html`, design space | A rotatable 3D view of the same filtered rows: symbol rate (log) × bits per symbol × parallel lanes (log2), with "fast and narrow" and "slow and wide" arrows. Bits per symbol is lane rate / symbol rate rounded to the nearest format (NRZ 1, PAM4 2, PAM6 2.6, PAM8 3, 16QAM 4), so FEC and coding overhead do not split a format; rows with only one of the two use their stated single format. Lanes is `Lanes`, else `WDM_ch`, else 1 (counted in the caption). Designs without a symbol rate or a single format are left out (290 of 796 today). Drag or use the arrow keys to rotate; presets for the three flat views; colour by type/group or by year; a symbol-rate floor (default 1 GBd, 13 slower designs then counted as outside the range); a side panel with the bits-per-symbol and lane-count distributions and the leaders in view; SVG and 300 dpi PNG export of the current view on white. The header toggle switches between light and dark themes (remembered in the browser). |
| `plots/*.png`, `plots/*.svg` | Static Murmann-style plots (list below), explained in [plots/README.md](plots/README.md). |
| `paper/` | The short paper (LaTeX and PDF). `python paper/figures.py` redraws its figures from the CSV files. |
| `data/transmitter_survey.csv`, `receiver_survey.csv`, `transceiver_survey.csv` | Snapshots of the three data sheets plus derived columns. Regenerated by the build; do not edit. |
| `data/screening.csv`, `data/field_dictionary.csv` | Snapshots of the Screening sheet and of the column definitions. |
| `data/candidates/other_venues.csv` | Crossref candidates from the other venues with the title prefilter (input of `screen17_other_venues.csv`). |
| `data/verification/` | Numeric report, batch change logs and source records. `fulltext_inventory.csv` maps external papers to rows. `fulltext_checks.csv` records individual numeric checks and their basis. |
| `data/curation/batch*.txt` | The curation patches that filled the workbook, with the reasoning for each value in its Notes. |
| `archive/prototype_2026-10-21/` | The earlier JSSC-only CSV prototype (data, dashboard, plots, scripts, workbooks), kept unchanged for reference. |

## Updating the survey

Requirements: Python 3.9+, `openpyxl`, `matplotlib`.

1. Edit `xls/OpticalSurvey.xlsx` (add a row, fix a value, change `Evidence` to `Human verified` after checking a paper).
2. **Close the workbook in Excel** (Windows locks open files).
3. Run:

```
python scripts/validate.py
python scripts/build.py
```

`validate.py` lists **errors** (bad or duplicate IDs, text in numeric columns, broken `Same_chip` links, missing `Evidence`), which stop
the build, and **warnings** (values outside the drop-down lists or plausible ranges, power / rate / energy that do not agree,
sensitivities without OMA/average), which do not. `build.py` rewrites the CSVs, plots and dashboard. `build.py --no-plots` skips
matplotlib.

A new row needs a unique ID (`ISSCC<year>_<paper>`, or `<VENUE><year>_<FirstAuthor>` with VENUE one of JSSC, VLSI, CICC, ESSCIRC,
ASSCC, SSCL, OJSSCS, TCASI, TCASII, JLT, TMTT, MWTL, OFC, ECOC, PTL, BCICTS, RFIC or IEDM and optional suffix `-b` or `-c` for further points), Venue, Year, Title,
and whatever the paper reports. Blank means not reported; never type 0 for unknown.

## Conventions

- **Rate_Gbps** is per lane at the reported operating point (the fastest point with reported metrics; other points go in Notes or a
  `-b` row). Coherent drivers and TIAs: raw rate per I or Q tributary (baud x bits). Coherent TRX: per wavelength. TRX
  `Agg_Gbps` is the whole chip or link.
- **Baud_GBd** uses the reported symbol rate when available. In batch 23, `Derived baud rate` in Notes identifies a calculated
  rate and the selected mode. Divide lane rate by bits per symbol for that mode. For example, PAM4 carries two bits per
  symbol. A single I or Q tributary of 16QAM carries two, whereas the combined single-polarization signal carries four.
  Treat derived values as nominal if the quoted bit rate is rounded. See the change log for each calculation.
- **Power_mW / Energy_pJb** cover only the blocks in `Power_scope`. TX and RX power is per lane; TRX power is the total for the
  scope. Laser power is excluded unless `Laser_incl = Y`; thermal tuning unless `Tuning_incl = Y`. When only power is reported,
  the build computes `Energy_calc_pJb` = power / rate and marks `Energy_basis`.
- **Sensitivity** (`Sens_dBm`) is at the paper's own error-rate target (`Sens_BER`, e.g. 1e-12 or the KP4 2.4e-4) and is OMA or
  average power (`Sens_type`, `Not stated` when the paper does not say). The two are not interchangeable.
- **Same_chip** links conference and journal versions of the same chip (e.g. a VLSI or ISSCC paper and its JSSC extension; several
  IDs separated by `;`). The build marks one of them `Primary = Y` (better evidence, then more numbers, then the journal) so the
  plots and the dashboard's "One point per chip" count each chip once.
- **Evidence** records how each row was curated. `Full text (auto)` indicates extraction from a paper. `Full text (cross-checked)`
  adds a second check against the text, figures or tables. Subsequent cell edits can leave open items in
  `data/verification/crosscheck.csv`. The checker uses source text, calculations and documented decisions in
  `data/verification/manual_checks.csv` and `data/verification/fulltext_checks.csv`. The plots and the dashboard do not mark evidence; every marker is filled. A person must check the paper to
  assign `Human verified`. Most ISSCC digest comparison tables are images,
  so some ISSCC power figures are missing; the text of JSSC PDFs from about 2006-2014 lost minus signs and Greek letters, so signs
  were restored only where unambiguous and lost values are left blank with a note.
- **Bandwidths:** `BW_GHz` is the electrical 3-dB bandwidth of the circuit; `EO_BW_GHz` (TX) and `OE_BW_GHz` (RX) are measured
  with the optical device. `Zt_dBOhm` is the maximum transimpedance (or the value the paper's table pairs with its bandwidth and
  noise); the programmable range goes in `Gain_range_dB`. Conditions of THD, jitter, overload and dynamic range are in Notes.
- **Bounds** (BER < 1e-12, BW > 50 GHz): the number goes in the numeric column, the inequality in Notes or BER.

Every column is defined in the Fields sheet (and as a comment on each header cell).

## Scope

Included: TIAs and optical receiver front-ends, complete optical receivers, VCSEL / laser / modulator drivers, optical transmitters
(EIC + PIC), complete optical links and transceivers including PAM4 and coherent DSP line-side chips, burst-mode PON, and
free-space / visible-light links. Electrical-only components (SerDes, CDR, retimer, ADC/DAC without an optical interface),
photonic devices without electronics, and optical clocking are kept as `related` in the Screening sheet.

Three JSSC papers (2006-2007, A. Maxim) carry IEEE notices of violation of publication principles (falsified data) and are excluded.

## Plots

| File | Axes |
|---|---|
| `tx_energy_vs_rate` | TX energy per bit vs. lane rate, by device (VCSEL, microring, MZM/EAM, other) |
| `tx_swing_vs_rate`, `tx_er_vs_rate` | Driver output swing and optical extinction ratio vs. lane rate |
| `rx_energy_vs_rate` | RX energy per bit vs. lane rate, by receiver scope (TIA/AFE, full RX, coherent) |
| `rx_sensitivity_vs_rate` | Sensitivity vs. lane rate; marker = OMA / average / not stated |
| `rx_irn_vs_bw`, `rx_tia_fom_vs_rate` | TIA/AFE input-referred noise vs. bandwidth; Zt x BW / P vs. lane rate |
| `trx_energy_vs_rate`, `trx_throughput_vs_year` | Link energy per bit vs. lane rate by platform; aggregate throughput vs. year |
| `energy_vs_year`, `lane_rate_vs_year` | TX / RX / TRX small multiples over time |
| `lane_rate_trend`, `energy_trend` | Average of the three best IM/DD designs to date, for TX, RX and TRX |

Circles are ISSCC, squares JSSC, triangles other conferences, diamonds other journals. The static plots leave out designs below
1 Gb/s per lane and say how many; the dashboard shows them.

## Curation tools

The [external PDF checks](data/verification/fulltext_checks.csv) use page numbers counted from the start of each file,
including repository covers. Run `python scripts/fulltext.py <pdf-directory>` with `pypdfium2` installed to reproduce
the literal number and unit matches on identical PDF files. The survey stores the checks and file fingerprints.
The PDFs stay outside the project. Figure readings and calculations have a separate basis in the CSV.

To screen a new local folder of PDFs or ZIP archives against the pending workbook rows, run
`python scripts/fulltext.py <folder> --scan candidates.csv`. Use a new output filename for each scan.
This command skips previously reviewed files by SHA-256, reports title or DOI matches and identifies fields
needing inspection. Confirm the publication version and the measurement conditions on the indicated pages.
Screening leaves the workbook unchanged.

Most of these scripts read the local ISSCC/JSSC full-text databases (`../ISSCC_PAPERDB`, `../JSSC_PAPERDB`) and are only needed
to add papers from them:

- `scripts/discover.py`: keyword screen of both corpora into `data/screening_fulltext.csv` (kept local; the decisions are in
  `data/screening.csv`).
- `scripts/crosscheck.py`: locates every full-text value again in the source pages (`data/verification/crosscheck.csv`);
  `--promote` marks fully located rows `Full text (cross-checked)`.
- `scripts/discover_venues.py` (no local database needed): Crossref search of the other venues into
  `data/candidates/other_venues.csv`; `--abstracts` fetches abstracts from OpenAlex into the git-ignored cache
  `data/candidates/.cache/`.
- `scripts/cards.py`: prints abstract / result / conclusion excerpts for a batch of rows (`--batch RX --year 2024 --compact`).
- `scripts/apply_patch.py data/curation/batchNN.txt`: applies lines like
  `RX ISSCC2025_36.7 | Rate_Gbps=64; Energy_pJb=1.54; Notes=...` to the workbook (a leading `+` adds a row, a value of `-` clears a cell;
  it refuses unknown IDs and columns).
- `scripts/maint.py rename|merge|delete SHEET ID ...` renames, merges or deletes rows and rewrites `Same_chip` links;
  `maint.py normalize` folds spelling variants (`schema.ALIASES`) into the drop-down values and refreshes the README and Fields
  sheets; `maint.py screening FILE.csv` adds screening decisions to the Screening sheet (matched by DOI).
- `scripts/make_master.py`: one-time creation of the workbook (refuses to overwrite it).

## Known gaps

- No row is `Human verified` yet; the next step is checking values against the papers, newest first, starting with the
  rows that drive the plot frontiers.
- 36 validation warnings remain. 25 full-text rows lack one of the validator's main performance metrics.
  `JSSC2002_Kishine` uses Technology `SST Si-bipolar`, which is outside the list. Galal's dual-use laser/modulator driver
  falls outside the Device list, and two batch-28 TRX rows use Platform values outside the list. Two batch-38 rows
  do the same for Integration and one for PD, and the 9.4 fJ/b of `OFC2015_Timurdogan` is below the default range. The integrated PDs in
  `ESSCIRC2008_Tavernier` (5 mA/W) and `ESSCIRC2019_Diels` (2.2 mA/W, Schottky) are below the default responsivity
  range. `ESSCIRC2012_Fisher` keeps the paper's 372 pJ/b, which does not equal its power divided by the 75 Mb/s test rate.
- Batch-28 rows that may not belong as `included`: `TCASII2022_Abdollahi` (simulation only, no measured silicon),
  `TCASI2024_Barmaki` (switching LED power converter, no IC numbers) and `VLSI2025_Davis` (TFLN converter measured, CMOS
  driver only simulated).
- `JSSC2026_Krishnamurthy` keeps PD `Ge PD`, which the paper does not state for this 850 nm VCSEL link.
  `JSSC2002_Kishine` Vout 750 mVpp is read from the Fig. 15 scope trace (single-ended DEMUX output); the paper prints
  no output-swing value.
- `JSSC2003_Galal-b` (limiting amplifier only) and `JSSC2001_Han` (RF-over-fiber modules) are candidates for `related`.
- Abstract-level rows often lack power scope, sensitivity type or complete test conditions. Some OpenAlex abstracts
  contain the paper's opening paragraph, as flagged in Notes.
  Conference papers that later appeared in a journal are linked by `Same_chip`; the journal row represents the chip.
- Other venues not yet searched: JSTQE, IMS, and the BCICTS predecessors BCTM and CSICS (before 2018). Crossref has no ECOC
  records for 2009, 2011, 2016 and 2022-2024 (those proceedings were published outside IEEE), so those years are missing.
  OFC and ECOC were searched with circuit keywords rather than enumerated, so papers whose titles name no circuit can be missed.
- Only 45 rows have a `Table_checked` entry, including papers with no comparison table. In the local databases the JSSC tables and most ISSCC
  tables are images; only five ISSCC tables (7.8 in 2013, 12.1 in 2024, 14.2, 18.1 and 23.6 in 2026) survive in the text layer.
  The body text of every ISSCC/JSSC full-text row has been mined for empty spec cells (batch 22), so what is still empty there
  is mostly only in the tables or figures. The PDFs are now local (batch 38), but their text was searched for the blank
  columns only; tables that are images were read just for the values in question.

## Attribution

Inspired by B. Murmann, "ADC Performance Survey", https://github.com/bmurmann/ADC-survey. Independent project, not affiliated with
IEEE or with that survey. Paper titles, DOIs and reported numbers belong to the cited works; no PDFs are redistributed.
