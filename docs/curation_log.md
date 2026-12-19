# Curation log

## 2026-12-19 — Plots page, short paper and publication

- `plots/README.md` explains every static plot. Two trend plots are new: `lane_rate_trend` and `energy_trend` (geometric mean
  of the three best IM/DD designs to date).
- Fixed: `rx_sensitivity_vs_rate` counted the designs with Sens_type `Not stated` but did not draw them.
- The static plots leave out designs below 1 Gb/s per lane and state the number. The note that every DSP-based link
  includes the DSP was wrong and is removed (`ISSCC2024_7.1` excludes it).
- `paper/` holds a three-page paper about the survey.
- The workbook no longer stores personal names in its file properties, and `data/screening_fulltext.csv` (raw index of the
  local databases) is kept out of the repository. No survey value changed.

## 2026-12-19 — Last two OFC papers; ECOC papers without access (batch 39)

- [Batch 39](../data/curation/batch39_ofc2024.txt) reads the two OFC 2024 PDFs supplied by the user (pp. 1-3 each).
  - `OFC2024_Sobu` is now the 56 GBd PAM4 point: 112 Gb/s, 5.99 pJ/b, 0.31 mm2, 28 nm CMOS. The abstract row had mixed it
    with the 16QAM point, so its link type changes from Coherent to IM/DD. The new row `OFC2024_Sobu-b` holds 50 GBd
    16QAM: 200 Gb/s, 5.46 pJ/b, 0.62 mm2, BER 5.8e-3.
  - `OFC2024_Wakita` gains the driver power (0.4 W per channel), chip area, wavelength and modulation. Its journal version
    `JLT2025_Wakita` gains 0.5 W per channel (p. 3). Both keep the rate empty because only net rates are given.
- The nine abstract-only ECOC papers cannot be obtained. Their inventory Access is `No access`, and `needs_fulltext.py`
  leaves such papers out of the list. Their rows stay in the survey as `Abstract only`.
- Result: 796 rows from 768 papers, 787 full text and nine abstract level. 783 rows are cross-checked with every value
  located. The download list is empty.

## 2026-12-18 — Downloaded PDFs: 95 papers upgraded, ISSCC/JSSC blanks filled (batch 38)

277 PDFs were added to `Full_Papers/`: 79 ISSCC, 107 JSSC, 25 MWTL and 66 OFC. Each was matched to a survey paper. Across
the batch 140 rows changed: 892 empty cells filled and 32 values changed.

**Abstract-only papers** ([patch](../data/curation/batch38_fulltext.txt)).

- 95 papers (96 rows) are read in full: 66 OFC, 25 MWTL and four JSSC. Page numbers are in Notes and in
  `fulltext_checks.csv`. All 96 rows are `Full text (cross-checked)`.
- Values the abstract pass had wrong or rounded: `MWTL2003_Radisic` gain 21.4 dB, `MWTL2003_Tian` bandwidth 35 GHz,
  `MWTL2022_Lin` swing 4 Vppd at the listed rate, `MWTL2025_Zhong` active area 0.45 mm2, `OFC2007_Palkert` power 2500 mW,
  `OFC2011_Zheng` power 31.78 mW, `OFC2019_Li` TDECQ 0.5 dB with the laser outside the power, and `OFC2023_Osman`
  108 Gb/s.
- Labels corrected: `OFC2016_Milivojevic` is a coherent IQ-MZM transmitter, `OFC2026_Deng` is SiGe BiCMOS,
  `OFC2023_Movaghar` is SOI CMOS and `OFC2020_Hong` uses a Ge PD. `MWTL2026_Li` and `JSSC2026_Xu` give sensitivity as
  OMA; `OFC2006_Schares` and `OFC2007_Masini` as average power.
- `OFC2026_Sobu` is a simulation study and `OFC2019_Fan` reports no circuit number; both stay without a performance value.

**ISSCC and JSSC papers read earlier from the text databases** ([patch](../data/curation/batch38b_isscc_jssc.txt),
[labels](../data/curation/batch38c_labels.txt)).

- The text of the 182 PDFs was searched for the columns still blank, and 47 rows are updated. Simulated and
  design values found this way went to Notes only.
- The open items of four rows are settled. `JSSC2017_Huang` and `JSSC2019_Lee` print a 100 fF PD. Lee's 66 dBOhm, 10 GHz
  and 1.43 uArms are simulated, as is the 67 dBOhm of `ISSCC2026_23.6`; Notes now say so. The 3.82 mm2 of 23.6 is the
  die, and its -25.8 dBm was measured at 1310 nm. `ISSCC2025_36.7` prints no front-end gain, bandwidth or noise; its
  cells hold the simulated values of `JSSC2026_Abdelrahman`. The 38b patch cleared these 13 cells and
  [38d](../data/curation/batch38d_simulated.txt) put them back.
- `ASSCC2013_Lexau`: 33 mW is the whole eight-lane array, so Power_scope now says so. The hand-entered values of
  `RFIC2026_Zeng` are confirmed: 102.4 Gb/s/mm and 32 Gb/s/mm2 follow from two 2.5 x 1.6 mm dies, 0.12 pJ/b from the
  30 mW phase shifter, and 5 dB is the measured TX insertion loss.

**Result.** 780 rows are cross-checked with every value located; 11 rows from 11 papers still rest on abstracts.
`needs_fulltext.py` also matches a PDF by venue folder and file name, because page 1 of `ISSCC2026_23.4` and
`JSSC2025_Omirzakhov` prints only a cited paper's DOI.

## 2026-12-14 — TX / RX front ends of the transceivers (batch 37)

**Batch 37: TRX front-end performance** ([patch](../data/curation/batch37_trx_afe.txt)).

- The TRX sheet gains seven columns after `Tuning_pJb`: `TX_Swing_Vppd`, `TX_BW_GHz`, `RX_Zt_dBOhm`, `RX_BW_GHz`,
  `RX_IRN_uArms`, `RX_IRN_pA_rtHz` and `RX_Cpd_fF`. They use the units and plausible ranges of the TX and RX columns with
  the same names (`schema.AFE_BASE`).
- All 121 full-text TRX papers were searched for driver swing and bandwidth, TIA transimpedance, bandwidth, noise and PD
  capacitance. 86 rows report at least one, 200 values in all. Each row's Notes gain an `AFE (batch 37)` note with the page,
  and say when a value is simulated, a design target, a bound, single-ended, or an E/O or O/E bandwidth.
- ISSCC digest sources also include the first page of the next paper. Values were taken only from a paper's own pages; for
  example the 1 Vppd and 56 GHz on the page after `ISSCC2024_7.1` belong to paper 7.2.
- Every value is located by `crosscheck.py`: 178 directly, 22 with a manual basis (kOhm or kV/A gains, nArms noise and
  lost unit glyphs). 85 of the 86 rows are `Full text (cross-checked)` again.
- `RFIC2026_Zeng`: the `Laser_dBm` cell held text ("20.2 for input and -2.3 for LO input"), which stopped the build. It is
  now 20.2, the signal-laser input in the paper, and the LO input of -2.3 dBm is in Notes. Its hand-entered shoreline
  density 102.4, tuning energy 0.12 pJ/b and area 8 mm2 are not in the paper text, and its channel loss of 5 dB equals the
  modulator insertion loss; the row stays `Full text (auto)` until these are checked.

## 2026-12-14 — New PDFs, affiliations, same-chip links and open checks (batches 33-36)

**Batch 33: the four PDFs added to `Full_Papers/`** ([patch](../data/curation/batch33_new_pdfs.txt)).

- `TCASI2026_Li` is read in full (pp. 1-11; Table I is an image and was read from the rendered page). The workbook now
  records:
  - 2 V stacked TIA cores, 72 mW, 0.72 pJ/b and 1.02 x 0.55 mm2;
  - a 0.9 A/W, 10 fF monolithic PD;
  - 8.2 dB gain range, THD 2.4%, 0.98 mApp linear input and 300 mVpp output.

  The main row stays at 100 Gb/s PAM-4 (8-tap DFE in the error detector). The 50 Gb/s NRZ point, −13.81 dBm OMA at
  BER 1e-12 without equalization, is the new row `TCASI2026_Li-b`.
- `JLT2016_Che` (IEEE 802.15.7 VLC transmitter SoC, journal version of `VLSI2015_Hussain`) is upgraded from its abstract.
  It records 1.25 mW VLC power, about 5 nJ/b (Table IV) and 8 mm2 with pads.
- The file in `Full_Papers/ESSCIRC` for `ESSCIRC2019_Bozorgi` is the SSCL letter (10.1109/LSSC.2019.2935558) presented at
  ESSCIRC 2019. The ESSCIRC row now carries the same full-text values as `SSCL2019_Bozorgi`, and both rows gain the
  Ge-PD 15 fF and 1 A/W.
- `VLSI2023_Chang` was cross-checked from a web copy. It now points to the local IEEE PDF; its values are unchanged.

All six rows have inventory and check records against the local PDFs and are `Full text (cross-checked)`.

**Batch 34: affiliations** ([patch](../data/curation/batch34_affiliations.txt)).

- 566 rows had no affiliation. OpenAlex authorships give the first author's institution for 526 of them; each was
  checked against the row's first-author surname. The two mismatches are a Japanese-script name and a dotless ı, both the
  right author.
- Names are shortened to the workbook's style (UC Berkeley, MIT, IHP, ...) and at most two institutions are kept.
- 40 rows have no institution in OpenAlex and stay empty.
- Affiliation is outside the row hash, so no check was invalidated.

**Batch 35: same-chip links** ([patch](../data/curation/batch35_same_chip_links.txt)).

A scan over all rows paired papers from different venues within two years by title similarity, first-author surname and
equal values. 89 candidates came out. 15 are linked: each has matching node, rate and power or energy, and the JSSC
ones were confirmed in the PaperDB text (a conference reference or the same numbers).

- **New links:**
  - `JSSC2018_Ozkaya` and `VLSI2017_Cevrero`, which have the same title;
  - `TMTT2026_Liu` and `RFIC2025_Liu`;
  - `JSSC2022_Mansuri` and `CICC2021_Inti`, which have the same title;
  - `JSSC2009_Tavernier` and `ESSCIRC2008_Tavernier` (74.16 mW design);
  - `MWTL2025_Chen` with `SSCL2025_Chen` and `PTL2024_Chen` (same 4-channel LPO TIA);
  - `JSSC2020_Diels` and `ESSCIRC2019_Diels` (28 nm);
  - `JLT2016_Saeedi` and `RFIC2014_Saeedi`;
  - `JSSC2012_Dong` and `CICC2011_Dong`;
  - `ESSCIRC2023_Hecht` and `OFC2023_Hecht`;
  - `JSSC2026_Balamurugan` and `VLSI2025_Mishra`;
  - `BCICTS2021_Hersent` and `TMTT2024_Hersent`;
  - `BCICTS2023_Hersent` and `TMTT2025_Hersent` (AMUX-driver3);
  - `JSSC2012_Liu-RX` and `ASSCC2011_Amberg`;
  - `JSSC2025_Qi` and `ASSCC2024_Ma`;
  - `JLT2021_Eppenberger` and `OFC2021_Eppenberger`.
- **Corrected:**
  - `JSSC2018_Ozkaya` was linked to `ISSCC2018_16.3`, the 56 Gb/s burst-mode receiver. Its text cites only the ISSCC
    2017 data path, and its title is that of the VLSI 2017 paper, so the ISSCC 2018 link is removed.
  - `JSSC2020_Diels` records the 28 nm receiver but was linked to the 40 nm `ESSCIRC2018_Diels`. The 40 nm receiver of
    the same JSSC paper is the new row `JSSC2020_Diels-b`: 1 Gb/s, 1.4 dBm at BER 3.3e-11, 41.5 mW, 0.0252 mm2. It is
    linked to the ESSCIRC 2018 row.
- **Left unlinked:**
  - `MWTL2022_Hersent` (the TMTT 2025 notes give its 2.4 Vppd result to driver1, while `BCICTS2023_Hersent` uses
    driver3);
  - `ECOC2026_Declercq`, whose coherent front end probably reuses the TIA of `JLT2025_Declercq` (77 dBΩ, 67 GHz) but
    whose web copy is not on disk to confirm;
  - pairs whose numbers differ, for example `ISSCC2016_23.5` and `TMTT2018_Awny`, or `VLSI2017_Nakano` and
    `ECOC2017_Nakano`.

Same_chip and Notes are inside the row hash, so the inventory and check rows of the relinked rows were re-keyed. Their
values did not change.

**Batch 36: open cross-check items** ([patch](../data/curation/batch36_crosscheck_items.txt)).

- **Batch-19 rows from the published reference PDFs.** Ten rows read in batch 19 from those PDFs had no inventory or
  check records:
  - `OFC2023_Hecht` and `-b`;
  - `MWTL2026_Xu`;
  - `TCASI2026_Mishra`;
  - `JLT2018_Moeneclaey`;
  - `ESSCIRC2026_Yang` (author's final version);
  - `OFC2026_Le`;
  - `OFC2025_Parvizi`, `-b` and `-c`.

  They now have both, 76 values in all: 54 found in the text, the rest confirmed by hand. The hand-confirmed values
  include Table IV of the JLT paper (image) for h0 = 67 dBΩ, Fig. 7 of the ESSERC paper for the 1550 nm laser, and
  "more than 5500 Ω" for Parvizi's 75 dBΩ (a lower bound).
- **Hand-entered values.** `JSSC2026_Krishnamurthy` GDV_ps 10 is confirmed on p. 3 of its archived PDF (simulated, a
  bound). `JSSC2002_Kishine` Vout 750 mVpp is not printed in the paper; it matches the Fig. 15 scope trace (about
  1.5 div at 500 mV/div, single-ended DEMUX output), and the row's note now says so.

The numeric report now covers 685 rows, 681 of them clean. The other four are `ISSCC2026_23.6`, `ISSCC2025_36.7`,
`JSSC2019_Lee` and `JSSC2017_Huang`. Their open values sit in image tables or figures, and their PDFs are not on this
computer; all four papers are on the download list.

Result: TX 262 (224 chips), RX 385 (330), TRX 148 (122) = 795 rows from 768 papers. 688 rows are full text and 107 are
abstract level. The download list has 288 papers (Part 1: 106, Part 2: 182). Validation gives 0 errors and 34 warnings.

## 2026-12-14 — MWTL before 2025 and MWCL (batch 32)

MWTL was called Microwave and Wireless Components Letters (MWCL) from 2001 to 2022, and Microwave and Guided Wave
Letters before that. All three are entered as venue MWTL, the way a renamed journal keeps one venue code. A Crossref pass
over 2000–2024 returned 137 + 6,888 + 876 articles. Two filters were applied:

- the discovery title filter, with the TMTT circuit-word requirement;
- a wider title check: Gb/s, TIA, limiting amplifier, CDR, and optic/photo/fiber words without a circuit word.

Together they gave 154 hits, none screened before. OpenAlex abstracts were read for 28 candidates, and the
[screening](../data/curation/screen32_mwcl_mwtl_2000_2024.csv) came out as follows:

- **Included, abstract level** ([patch](../data/curation/batch32_mwcl_mwtl_before_2025.txt)), 16 papers in 17 rows:
  - **TIAs and receivers:**
    - `MWTL2024_Cao`: 64 GBd linear TIA for coherent receivers, over 67 GHz, THD below 2%.
    - `MWTL2021_Dziallas`: 97 GHz, 66 dBΩ, 6.3 pA/√Hz SiGe TIA.
    - `MWTL2018_GarciaLopez`: 75 GHz, 10.9 pA/√Hz TIA.
    - `MWTL2015_Awny`: 40 Gb/s monolithic SiGe photonic receiver, −3 dBm.
    - `MWTL2010_Fields`: 110+ GHz InP TIA.
    - `MWTL2020_Costanzo` and `MWTL2018_Costanzo`: 55 and 65 nm CMOS TIAs.
    - `MWTL2015_Taghavi` (two TIAs, two rows), `MWTL2006_Hwang`, `MWTL2003_Tian` and `MWTL2001_Freundorfer`.
  - **Drivers:**
    - `MWTL2022_Hersent`: InP AMUX-driver, 108 GHz, 100 GBd PAM-4 at 2.4 Vppd.
    - `MWTL2021_Jyo`: 67 GHz linear driver in a 96 GBd DP-16QAM COSA.
    - `MWTL2022_Lin` and `MWTL2018_Li`: 40 Gb/s CMOS modulator drivers.
    - `MWTL2003_Radisic`: 40 Gb/s EAM driver.
- **Related (6):** a PAM-4 combiner/driver whose optical use is not stated, 43–45 Gb/s decision circuits, an SFI-5 data
  recovery circuit, a Hilbert transformer for optical SSB, and a subcarrier-multiplexing RF transmitter.
- **Excluded (132):** mostly microwave photonics and radio-over-fiber (42), photonic-crystal and quasi-optical
  structures, optically controlled microwave parts, RF and wireless circuits, and electrical wireline equalizers.

`MWTL2022_Hersent` is probably the AMUX-driver used in `BCICTS2023_Hersent`. It is not linked, because neither abstract
says so. MWTL (with the MWCL ISSNs) is now a venue in `scripts/discover_venues.py`, with no circuit-word requirement,
because optical-receiver titles there often have no circuit word.

Result: TX 262, RX 383, TRX 148 = 793 rows from 768 papers. The download list has 292 papers (Part 1: 109).
Validation gives 0 errors and 34 warnings.

## 2026-12-14 — Other journals' Early Access (batch 31)

The batch 30 pass was repeated for SSCL, OJSSCS, TCAS-II, JLT, TMTT, MWTL and PTL from January 2025: 8,403 articles,
1,104 of them without an issue or pages yet. SSCL and OJSSCS publish without issues, so every article of theirs counts.
The discovery title filters were used, and JLT, TMTT and PTL also need a circuit word. SSCL, OJSSCS, TCAS-II, JLT, TMTT
and PTL had no unscreened optical title. TCAS-I was refreshed the day before (batch 27).

MWTL had never been part of the venue discovery; before this batch only `MWTL2026_Xu` was in the survey. 33 MWTL title
hits were unscreened. A wider title check of the four circuit letters and journals (receiver, driver, Gb/s, PAM-4 ...)
added 11 candidates. The [screening](../data/curation/screen31_journals_2025_2026.csv) of these 44 was decided from
their OpenAlex abstracts:

- **Included, abstract level** ([patch](../data/curation/batch31_journals_early_access.txt)):
  - `MWTL2026_Chen` (Early Access): 28 nm TIA for CPO, 37 GHz, 72 dBΩ, −8.95 dBm OMA at 28 Gb/s.
  - `MWTL2025_Chen`: 4 × 112 Gb/s SiGe LPO receiver, 1.9 µArms, THD below 4%, 1.65 pJ/b.
  - `MWTL2026_Li`: 80 Gb/s monolithic PAM-4 receiver in 45 nm SOI, −9.64 dBm.
  - `MWTL2026_Zhou`: monolithic InP 25 Gb/s receiver, −24 dBm at BER 1e-2.
  - `MWTL2026_Wu`: 40 GBd PAM-4 TIA with a gain–bandwidth tracking loop.
  - `MWTL2025_Su`: 38.8 GHz differential TIA.
  - `MWTL2025_Zhong`: 5 Gb/s inductorless optical receiver.
  - `MWTL2026_Chien`: 27 GHz TIA with ESD co-design.
  - `MWTL2025_Nagatani`: AMUX-based IQ modulator for 168 GBd 16QAM optical signal generation.
- **Related:** a SiGe CTLE for optoelectronic links, and a 64 GBd PAM-4 driver whose optical use is not stated.
- **Excluded:** 33 papers: microwave filters, sensors, metasurfaces, photonic radar and microwave photonics,
  mm-wave links, and electrical wireline receivers and CDRs.

MWTL and its predecessor MWCL before 2025 were left for batch 32. Result: TX 257, RX 371, TRX 148 = 776 rows from
752 papers. The download list has 276 papers (Part 1: 93). Validation gives 0 errors and 34 warnings.

## 2026-12-14 — JSSC Early Access (batch 30)

A fresh Crossref pass over JSSC from January 2025 returned 1,148 articles, 138 of them still in Early Access (no issue
or pages yet). The pass was compared with the Screening sheet and the data rows. 26 titles hit the optical prefilter
but had never been screened. A wider title check (receiver, driver, Gb/s, PAM-4, coherent ...) added one more, whose
title has no optical word. Their OpenAlex abstracts decided the [screening](../data/curation/screen30_jssc_2025_2026.csv):

- **Included, abstract level** ([patch](../data/curation/batch30_jssc_early_access.txt)):
  - `JSSC2026_Chowdhury`: direct-drive monolithic O-band coherent TX, 212 Gb/s 16-QAM, 0.91 pJ/b. It is the journal
    version of `ISSCC2026_23.5`, which stays the primary row because it is read in full.
  - `JSSC2026_Xu`: 60 Gb/s monolithic PAM-4 optical RX with a noise-canceling TIA and 2-tap DFE, −10.6 dBm, 1.7 pJ/b.
  - `JSSC2026_Cai`: 50 Gb/s 50G-PON burst-mode RX, 8 ns locking, 161 mW.
  - `JSSC2026_Selim`: 80 Gb/s QPSK analog carrier phase recovery for coherent optical receivers, 4.3 pJ/b.
- **Related:** one 30 Gb/s burst-mode CDR whose optical use is not stated.
- **Excluded:** the optical clock distribution paper (its VLSI 2025 version was excluded too), and 21 electrical
  wireline, RF, sensing, biomedical, LiDAR and security papers.

The 2025–2026 issues held no unscreened optical paper. The four new papers are in Part 1 of the download list
(267 papers in all). Result: TX 256, RX 363, TRX 148 = 767 rows from 743 papers. Validation gives 0 errors and
34 warnings.

## 2026-12-14 — Loss check and restore (batch 29)

**Check.** Every workbook backup was compared with the current workbook, cell by cell. The backups compared were the October
prototype, the copies saved before batches 17–22, 27 and 28, the Codex copies of batches 23–25, and the 2026-12-12 23:06 save.
The workbook, the CSV files and the dashboard payload agree on every cell. Every row has a venue, year, DOI, title,
authors and source. 28 of the 30 values that ever disappeared were logged corrections. Four items were not logged:

- `JSSC2020_Liao` (10.1109/JSSC.2020.2967560, 50 Gb/s PAM4 silicon-photonic transmitter) was a TX row of the October
  prototype but was in no sheet and not in Screening. The JSSC text database stores it as pages 22–36 of the document
  filed as the 39-GHz phased-array transceiver (JSSC May 2020), so the full-text pass never saw its title. A scan of
  the other long JSSC documents for optical papers stored the same way found no others.
- `OFC2025_Parvizi-b` and `-c`, the 212 Gb/s and 106 Gb/s operating points of batch 19, were dropped on 2026-12-11
  between 05:21 and 05:57 with no log entry. The main 226 Gb/s row was untouched.
- `ISSCC2026_23.6`: "DR >20.8 dB at BER 1e-2 (burst mode)" had moved from `DR_dB` to `Gain_range_dB`.
- `JSSC2002_Kishine`: `Energy_pJb` = 272 was cleared during the batch 26 repair. The dashboard still shows 272 pJ/b
  as Power/Rate (680 mW / 2.5 Gb/s), so the cell is left empty.

**Restore** ([patch](../data/curation/batch29_restore.txt)):

- `JSSC2020_Liao` was read from the database pages. Its Table I is an image and was not read. It is linked to
  `RFIC2019_Liao`, which it extends. The external checks of the RFIC row were re-keyed for the new `Same_chip` value; its
  numbers are unchanged. The cross-check located all eight numbers, so the row is `Full text (cross-checked)`. As the
  journal version it represents the chip, and the RFIC row becomes Primary = N.
- `OFC2025_Parvizi-b` and `-c` came back from the before-batch-22 backup with their values unchanged. Like the main
  row they were read from a web copy, so the checker has no local text to locate their numbers in.
- `ISSCC2026_23.6`: the 20.8 dB value is back in `DR_dB`.
- Screening has the Liao paper as `include`. The download list now names it under JSSC, and `VLSI2023_Chang` has left
  the list because its PDF is now in `Full_Papers/VLSI`.

Result: TX 255, RX 360, TRX 148 = 763 rows from 739 papers. The numeric report has 664 of 680 full-text rows clean.
Validation gives 0 errors and 34 warnings.

## 2026-12-13 — Dashboard: venue statistics instead of evidence coverage

- **Evidence filter removed.** The Evidence drop-down and the "Full text" and "Abstract only" stat tiles are gone; 680 of
  the 760 rows now come from full text. The tiles are now Design points (papers and year span), Venues (the venue with
  most points), Fastest lane and Lowest energy. Old links with `ev=` open without that filter.
- **Venue statistics.** The Evidence coverage panel and its "awaiting full-text review" export are replaced by one bar
  per venue, sorted by design points. On the All tab each bar is split into TX, RX and TRX in the plot's series colours;
  on a single tab it is one bar. Each row gives the year span, points and papers; the footer counts journals and
  conferences. Selecting a venue still filters the dashboard. The download list lives in
  [needs_full_text.md](../data/verification/needs_full_text.md).
- **Evidence marks removed as well.** All plot markers are filled; the "Abstract only" key is gone from the shape
  legend and from Download figure; the design table, row details and point tooltips no longer show Evidence, and the
  Methods footer no longer lists evidence counts. The Evidence column stays in the workbook, the CSV files and the
  dashboard's CSV export. The static plots in `plots/` also use filled markers now, without the "abstract-level
  value" legend entry or subtitle note.

## 2026-12-13 — Full text for 334 abstract-only rows (batch 28)

The user supplied 333 PDFs in `Full_Papers/<venue>/` (A-SSCC, BCICTS, CICC, ECOC, ESSCIRC, IEDM, JLT, PTL, RFIC, SSCL,
TCAS-I, TCAS-II, TMTT, VLSI; the OFC folder was empty). Each PDF was matched to its row by the title or DOI on page 1.
Two PDFs cover two rows each (`RFIC2024_Mahmud`/`-b`, `TCASII2016_Kim`/`-b`). The SSCL letter of Bozorgi was also filed
under ESSCIRC, so `ESSCIRC2019_Bozorgi` stays abstract only.

- **Reading.** Every paper was read for the row's columns, its operating point and its comparison table. Notes cite the
  PDF pages and keep the earlier abstract notes. Values were added or corrected in
  [batch28_fulltext.txt](../data/curation/batch28_fulltext.txt) (1,759 cells), and
  [batch28b_fixes.txt](../data/curation/batch28b_fixes.txt) holds five follow-up fixes found while recording checks.
- **No usable text layer.** `ASSCC2006_Kromer` and `VLSI2019_Hwang` were read from rendered pages. Tables or abstract
  equations that exist only as images were rendered for `CICC2025_Xia`, `ESSCIRC2019_Diels`, `JLT2012_Zheng`,
  `TCASI2014_Nakhkoob`, `TCASI2015_Taghavi`, `TCASI2024_Ma` and `TCASII2026_Zhao2`.
- **Checks.** [fulltext_inventory.csv](../data/verification/fulltext_inventory.csv) now lists the 334 rows with the PDF
  digest, page range and row signature. [fulltext_checks.csv](../data/verification/fulltext_checks.csv) has 2,244 new
  value checks: 1,683 found and 110 scaled by the strict matcher, 129 derived, and 322 manual with a basis and page
  (193 ok, 95 derived, 34 scaled). `fulltext.py` reproduced all 1,793 strict matches from the PDFs. Two O-band
  wavelengths are recorded as `band` in `manual_checks.csv`. `crosscheck.py --promote` raised 332 rows to
  `Full text (cross-checked)`. `TCASI2024_Barmaki` and `VLSI2025_Davis` have no numeric fields and stay `Full text (auto)`.
- **Corrections (examples).** `SSCL2025_Liu` energy 2.78 → 2.59 pJ/b; `TCASI2015_Taghavi` power 7 → 7.5 mW (conclusion
  and table); `TCASI2022_He` ER 5 → 7.4 dB; `JLT2012_Zheng` node 130 → 40 nm (the 130 nm is the SOI photonics);
  `JLT2016_Lange` rate 32 → 64 Gb/s; `ASSCC2014_Kim` area 0.8 → 0.48 mm²; `TCASI2011_Chujo` Ibias 30 → 26 mA;
  `TCASII2026_Zhao` and `JLT2017_Milivojevic` link type → Coherent; `VLSI2022_Kwon` wavelength 1550 → 1530 nm (EML);
  `TCASI2024_Ma` Zt 74 → 75 dBΩ, gain range 30.46 → 29 dB, BW 40 → 41 GHz (Table II); `TCASII2026_Zhao2` gain range
  31.7 cleared (not printed); `VLSI2019_Mehta` power now 4.9 mW, the driver and AFE that the 0.49 pJ/b covers.
  The sign of `SSCL2025_Chen`'s −9.7 dBm is lost in the text layer and confirmed by `PTL2024_Chen`.
- **Flagged, not removed.** `TCASII2022_Abdollahi` is simulation only. `TCASI2024_Barmaki` is a discrete LED power
  converter. `VLSI2025_Davis` measures a TFLN converter with a simulated CMOS driver. `TMTT2026_Liu` may be the same
  chip as `RFIC2025_Liu`. The README's Known gaps lists them.

Still to download: 80 papers ([needs_full_text.md](../data/verification/needs_full_text.md)): OFC 68 (7 IEEE Xplore,
61 Optica), ECOC 9 (6 Optica, 3 IET), and the IEEE papers of `ESSCIRC2019_Bozorgi`, `JLT2016_Che` and `TCASI2026_Li`.

Validation: 0 errors, 34 warnings. Survey: 760 design points from 738 papers, 680 of them from full text.

**Download list widened.** `needs_fulltext.py` now also lists every paper read in full whose PDF is not on this
computer. The JSSC text database points to PDFs under a folder that no longer exists, and the ISSCC database stores
none, so those rows have text but no PDF. The script indexes the local PDFs (`Full_Papers/`, `.codex-work/` and folders
given with `--pdf-dir`; here the root PDFs of the OFC reference folder). A PDF belongs to a paper by inventory digest,
by the DOI on page 1, or by the title at the head of page 1, and never when the inventory assigns it to a paper with
another DOI. Result: 263 papers, the 80 abstract-only ones plus 183 without a local PDF (JSSC 102, ISSCC 79,
`VLSI2023_Chang`, `OFC2025_Parvizi`). 54 of them note another version of the same chip that is on disk. Two JSSC rows
turned out to have local PDFs: `JSSC2012_Georgas` (filed as `ESSCIRC2011_Georgas.pdf`) and `JSSC2019_Lakshmikumar`.

## 2026-12-13 — TCAS-I review through 2026 (batch 27)

The original Crossref search covered TCAS-I through 2026. To catch papers published since then, the journal was
queried again by ISSN without the cache: 2205 articles in 2024–2026 (605, 748 and 852 by year), none dated 2027 yet.

- **Title prefilter.** Every title it flags (27) was already on the Screening sheet. For 2025–2026 that search had
  included only `TCASI2026_Mishra`, which has full text.
- **Wider title check.** 208 titles were checked by hand: those that only say receiver, transmitter, driver, Gb/s,
  PAM-4, light or photo. The abstracts of eight were read.
  - One is an optical receiver: Li et al., "Analysis and Design of a 7.9-pA/√Hz 100-Gbps Monolithically Integrated
    Receiver…", 45-nm CMOS SOI. It is added as `RX TCASI2026_Li` (Abstract only). From the abstract: Zt 65.5 dBΩ,
    29.4 GHz, 7.9 pA/√Hz, and −10.83 dBm OMA at 100 Gb/s PAM-4 with BER 2.4e-4.
  - The other seven are electrical wireline or memory links and are excluded.
  - All eight decisions are in [screen27_tcasi_2024_2026.csv](../data/curation/screen27_tcasi_2024_2026.csv) and the
    Screening sheet.
- **Gap.** The title prefilter misses receivers whose titles name neither optics nor a TIA. The other journals were
  not re-checked this way.

Validation: 0 errors, 13 warnings. Survey: 760 design points from 738 papers.

## 2026-12-13 — Dashboard: figure export, colours and logo

- **Download figure** (above the plot) saves the current view as an IEEE-style figure. Text is Times at 8 pt with
  9 pt axis titles. The axes are boxed, with inward ticks on all four sides and a light dotted grid. Log axes end on whole
  decades and are labelled 10ⁿ. Sizes are single column (3.5 in) or double column (7.16 in), and a preview shows the result.
  The figure shows what the plot shows: filters, zoom, hidden points, the frontier and point labels.
  - Formats: vector PDF, editable SVG, or a 600 dpi PNG that stores its resolution so it imports at print size.
  - The PDF uses the standard Times and Symbol fonts without embedding them. IEEE PDF eXpress requires embedded fonts,
    so run the final paper through Ghostscript, or use the PNG.
- **Colours.** The series palette is now blue `#2166c4`, vermillion `#e0602a`, green `#129a74` and dark grey `#444b57`
  for "Other"; dark mode uses `#4a8ee8`, `#ec7440`, `#22b08a` and `#c5ccd6`. The dataviz palette validator checked all
  pairs, as a scatter plot needs:
  - colour-blind separation ΔE ≥ 10.5 (target 8);
  - normal-vision separation ≥ 17.8 (floor 15);
  - every hue at least 3:1 against its background. The old orange and green fell below that on white.

  Evidence now uses the plot's own marker code everywhere: filled for full text, open for abstract only. That applies to
  the coverage bars, stat tiles and table. It no longer borrows teal and amber, which were close to the series hues.
- **Logo.** A new logo shows an eye diagram with an optical "pupil", and the same mark is now the browser-tab icon.
- **RFIC + IEDM.** The separate button is gone. Tick RFIC and IEDM in the Venue filter instead. Old `#rfic-iedm`
  links still open that selection.
- **Axis labels.** These now use proper symbols in the dashboard and static plots: mm², dBΩ, µArms, pA/√Hz, and
  Zt × BW / P (Ω·GHz/mW).

## 2026-12-12 — Workbook repair, abstract gaps and dashboard tools (batch 26)

**Repair.** The workbook saved at 23:06 had lost the RX `Sens_type` column, so 155 sensitivities had no OMA or average
label. `maint.py addcols` re-inserted the column, the values came back from the previous build's `receiver_survey.csv`,
and the RX drop-down lists and evidence shading were rebuilt for the new column positions. The hand-entered
`GDV_ps = <10` in `JSSC2026_Krishnamurthy` became the number 10 with the bound in Notes. All other hand edits were kept.
The scratchpad copy of the workbook as saved is the reference for this repair.

**Hand edits checked.** The external checks of `JSSC2002_Kishine`, `JSSC2026_Krishnamurthy` and `JSSC2026_Zhang` were
re-keyed to the new row signatures after the edits had been compared with the stored PDFs. Kishine's 0.5 um node, 3 x 5 mm
chip, 6 ps rms clock jitter and 272 pJ/b (680 mW / 2.5 Gb/s), and Krishnamurthy's 15 dB gain range were confirmed.
Four entries stay open in the [numeric report](../data/verification/crosscheck.csv). The README's Known gaps lists them.

**Abstract gaps.** A scan of the 409 cached abstracts of `Abstract only` rows found 395 number-and-unit mentions that
no cell held. Most are other operating points, transistor fT values or percentages. The
[patch](../data/curation/batch26_abstract_fill.txt) touches 32 rows: it fills 31 empty fields that belong to the row's
own operating point, corrects 5, and adds the test condition to Notes (five rows gain only a note). Evidence stays
`Abstract only`. Examples are sensitivities with their BER
(`CICC2010_Takemoto`, `TCASII2025_Ma`), dynamic ranges, an input-noise density and TDECQ, E/O-bandwidth and ER bounds.
One new design point, `TCASII2016_Kim-b`, holds the brief's second driver (25 Gb/s, 3.8 Vpp, 348 mW, 0.038 mm2).

Four rows mixed operating points and were corrected:

- `JLT2019_Lambrecht`: the 90 Gb/s row carried the 64 Gb/s power. It now has 222 mW and −7.1 dBm OMA at the KP4 limit.
- `JLT2021_Valenzuela`: the energy came from the other variant. Variant 1 has 162 mW and 2.53 pJ/b at the 64 Gb/s
  electro-optical point.
- `ASSCC2006_Kromer`: −7.5 dBm was measured at 30 Gb/s. At 40 Gb/s the abstract shows only an eye, so the row uses 30 Gb/s.
- `PTL2006_SaeKyoungKang`: the area cell held the 0.82 mm side length. The area is 0.672 mm2.

Validation: 0 errors, 13 warnings. The full numeric report locates every value in 331 of 345 full-text rows.

**Dashboard.** The plot now has drag-to-zoom (double-click or Reset zoom to return) and power-of-ten tick labels on
wide log axes. A best-in-class frontier draws the Pareto line for axes with a better direction, or the record line
against Year. Point labels appear when at most 80 points are in view. Copy link keeps the tab, axes, filters and zoom
in the address, so a review view can be bookmarked or shared. The sources are `scripts/dashboard.html`, `.js` and `.css`.

## 2026-12-12 — RFIC and IEDM, 2007–2026 (batch 25)

The [annual search](../data/verification/batch25_coverage.csv) returned 2,569 RFIC and 4,535 IEDM records identified by
conference series and DOI. The title filter selected 227 records. All had abstracts in OpenAlex.
Indexing delays and titles without optical or circuit terminology can leave gaps.

| Meeting | Abstracts screened | Papers included | Full papers checked | Related | Excluded | Design points |
|---|---:|---:|---:|---:|---:|---:|
| RFIC | 103 | 27 | 3 | 13 | 63 | 28 |
| IEDM | 124 | 2 | 1 | 48 | 74 | 2 |
| Total | 227 | 29 | 4 | 61 | 137 | 30 |

The [reading list](../data/verification/batch25_literature.csv) contains DOI links, sources and reasons for keeping
related papers outside the performance plots. The [screening decisions](../data/curation/screen25_rfic_iedm.csv)
include the 137 exclusions. The [IEDM 2026 program](https://ieee-iedm.org/wp-content/uploads/2026/11/2026_IEDM_Program_v3.pdf)
announces three [relevant contributions](../data/candidates/iedm2026_program.csv) scheduled after this review.
They remain outside the published-paper counts.

The 30 new rows comprise eight TX, 18 RX and four TRX designs. The two amplifiers in RFIC2024_Mahmud share
one DOI. Five RFIC papers have companion records in the earlier survey. Reciprocal Same_chip links let the
dashboard group these records. The TCASI2010_Kao row signature was refreshed after its link changed.
All previously checked values and page references remain unchanged.

The four accessible full papers have 32 numeric checks in [the audit](../data/verification/fulltext_checks.csv).
For RFIC2026_daSilva the energy calculation uses the 167.5 mW large-signal condition at 464 Gb/s.
IEDM2023_Huang reports 256 Gb/s across eight wavelengths. The expanded system's 7.08 pJ/b estimate is recorded
only in Notes. The other 25 papers remain at abstract level, giving 26 new rows in the full-paper queue.

To repeat discovery, run `python scripts/discover_venues.py --venues RFIC IEDM --abstracts --out data/candidates/rfic_iedm.csv`.
The source files for the offline page are `scripts/dashboard.html`, `scripts/dashboard.js` and `scripts/dashboard.css`.
The build embeds them with the survey data in `docs/index.html`.

## 2026-12-12 — External full papers and operating conditions (batch 24)

Of the 526 abstract-level rows in the saved workbook, 140 were reviewed from 131 distinct papers.
The sources comprise 50 IEEE Xplore archive papers and 81 public PDFs. Each design point has its own
page references, even when several rows share a DOI. The [inventory](../data/verification/fulltext_inventory.csv)
places the remaining 386 papers first. The 2012 journal version of Georgas and the differently titled preprint
associated with Chugh did not establish the identity of the target papers. Both entries remain pending.

| Sheet | New full-text rows | Data fields filled | Revised | Cleared | Still abstract-level |
|---|---:|---:|---:|---:|---:|
| TX | 50 | 143 | 19 | 4 | 130 |
| RX | 68 | 269 | 25 | 2 | 177 |
| TRX | 22 | 83 | 12 | 4 | 79 |
| Total | 140 | 495 | 56 | 10 | 386 |

The [patch](../data/curation/batch24_fulltext.txt) and [cell log](../data/verification/batch24_changes.csv) cover
925 cell changes, including 364 changes to source, evidence and notes. All 728 design-point IDs and their positions
were preserved. A cleared cell means that the original value could not be attributed to the selected test or field.
The previous value remains in the cell log.

- `ESSCIRC2026_Zabihpour` uses the demonstrated 22 Gb/s point. The 25 Gb/s target remains in Notes.
- `TMTT2025_Hersent` pairs the 100 GBd PAM4 test with AMUX-driver3. The 200 GBd NRZ eye and the 2.4 Vppd
  result came from two other circuits. The optical assembly bandwidth is recorded in `EO_BW_GHz`.
- `TCASII2022_SilvaValdecasa` now uses the better-than −26 dBm bound at 28 Gb/s. The −28 dBm bound is at 25 Gb/s.
- `OFC2013_Rakowski` uses the 4 Gb/s point where the table gives energy and ER. The 10 Gb/s result was a separate eye.
- `ESSCIRC2015_Settaluri` keeps the 6 Gb/s TX and 7 Gb/s RX energy values in Notes. The primary link operates at 5 Gb/s.

The [field checks](../data/verification/fulltext_checks.csv) cover 778 numeric values in 139 rows. There are 554
direct matches, 36 unit conversions, 63 baud calculations and 125 decisions based on figures, tables, unit
conversions or arithmetic. The latter use the existing `manual:` status convention and record the basis.
The checker skips year, lane count and WDM channel count. PDF pages include any repository cover. For calculations
the page list identifies the source pages reviewed. A numeric match alone cannot establish the measurement context.
Han's RF-over-fiber study has no eligible digital performance number and retains `Full text (auto)`.
No row was assigned `Human verified`.

The master, three CSV exports and dashboard agreed on all 728 rows. All 11 plot pairs were regenerated.
Validation returned 0 errors and 12 warnings. The 72 unresolved field checks in ten earlier rows are unchanged.
External checks are used only when the survey row, source URL, DOI and stored source fingerprint agree.
Re-running the PDF pass reproduced all 590 direct and converted matches. SHA-256 identifies the PDF bytes for
130 papers. For [VLSI2023_Chang](https://zhaoyaotian.com/download/A_Sub-500fJ_bit_3D_Direct_Bond_Silicon_Photonic_Transceiver_in_12nm_FinFET.pdf),
the full two-page paper was read through the web reader. Its fingerprint covers the extracted text lines
assigned to individual pages, lowercased and reduced to ASCII letters and digits. Its seven page-based checks
are separate from the local file replay. See the Access column in the inventory.

## 2026-12-12 — Operating points and missing specifications (batch 23)

The saved workbook contained 728 design points. The previous CSV included two additional RX rows.
This batch uses the workbook IDs throughout and leaves Screening, Fields and the row order intact.
The [patch](../data/curation/batch23_specs.txt) addresses existing IDs. The
[cell log](../data/verification/batch23_changes.csv) gives the original and replacement values, basis and DOI.
Filter by Sheet, ID and Change to review an individual correction.

| Sheet | Rows touched | Data fields filled | Revised | Cleared | Populated symbol rates, before → after |
|---|---:|---:|---:|---:|---:|
| TX | 172 | 337 | 14 | 11 | 28 → 164 |
| RX | 217 | 455 | 17 | 9 | 29 → 170 |
| TRX | 93 | 190 | 8 | 8 | 8 → 61 |
| Total | 482 | 982 | 39 | 28 | 65 → 395 |

The data counts exclude Notes, Source and Evidence. The log includes those 380 additional edits.
The fills include 78 supply voltages, 75 power scopes, 69 equalization descriptions, 49 TIA topologies and
45 BER entries. The 330 new symbol rates comprise 36 readings from sources or prior notes and 294 conversions.
One existing rate in `PTL2019_Coudyzer` received a calculation note. All 295 marked values pass the mode and
rate check in `scripts/crosscheck.py`. Calculations use the selected mode at the reported bit rate, which can be
nominal. Published symbol rates take precedence. For instance, `VLSI2025_Codega` retains 53.125 GBd for its
nominal 100 Gb/s lane. Coherent rates retain the distinction between a single I or Q tributary and a full channel.

### What changed

- **Operating points.** The TX and RX power fields refer to one lane. The log identifies conversions from
  array totals. Separate tests remain in Notes when a sensitivity, power, area or bandwidth belongs to a
  different mode, device or rate. For example, the [Xue transmitter](https://opg.optica.org/jlt/abstract.cfm?uri=jlt-43-10-4808)
  reports a 64 GBd integrated experiment. The standalone ring measurements no longer populate the integrated TX rate
  and electrical bandwidth fields.
- **Full texts.** Four rows now have full-text checks. [Galal and Razavi, section V](https://www.seas.ucla.edu/brweb/papers/Journals/G%26RDec03_2.pdf#page=8)
  describe distinct driver and limiting-amplifier tests. Die dimensions are recorded in Notes. For
  [Analui and Hajimiri, Fig. 10 and Table III](https://chic.caltech.edu/wp-content/uploads/2013/05/Analui_TIA.pdf#page=7),
  the electrical threshold stays in Notes and the optical sensitivity fields are empty. The bandwidth measurement
  uses 0.5 pF. For [Abdelrahman et al., section IV](https://www.researchgate.net/publication/395867834_A_Carrier_Phase_Recovery_Loop_for_a_32-pJb_24-Gbs_QPSK_Coherent_Optical_Receiver),
  the 24 Gb/s experiment uses electrical drive. The RX power excludes clock and data buffers. Numeric decisions
  are recorded in [manual_checks.csv](../data/verification/manual_checks.csv).
- **Abstracts.** Additional specifications come from the cached abstracts and the titles or public abstracts linked by DOI.
  Examples include [Balamurugan et al.](https://ieeexplore.ieee.org/document/11404735/),
  [Mondal et al.](https://ieeexplore.ieee.org/document/11165151/),
  [Zhang et al.](https://ieeexplore.ieee.org/document/11175910/),
  [Song et al.](https://eurekamag.com/research/111/134/111134585.php) and
  [Wang et al.](https://eurekamag.com/research/102/892/102892667.php).
  These records retain the abstract evidence level. No row was marked human verified.

### Checks and open items

The validator reports zero errors and five warnings. Two LED drivers (`JSSC2018_Gao`, `ISSCC2017_22.8`) and
`JSSC2006_Fattaruso` still lack a main performance metric used by the validator. The dual-mode Galal driver
falls outside the drop-down choices. The [Tavernier receiver](https://doi.org/10.1109/esscirc.2008.4681817)
reports 5 mA/W, which converts to 0.005 A/W and triggers the lower bound check.

The [second pass](../data/verification/crosscheck.csv) covers 202 full-text rows. It resolves all checked numbers
on 192. Eight external-source rows account for 66 values outside the local paper databases. For the following
six pre-existing values, verify the figures or comparison tables before treating them as confirmed.

| RX ID | Fields to verify |
|---|---|
| ISSCC2026_23.6 | Zt_dBOhm, Area_mm2 |
| ISSCC2025_36.7 | Zt_dBOhm, Gain_range_dB, BW_GHz, IRN_pA_rtHz |

The workbook retains these six values. Two prior jitter flags were resolved by converting femtoseconds
to picoseconds for `JSSC2017_Vera` and `ISSCC2021_8.6`. The latter is an upper bound.
All 728 records were compared across the workbook, refreshed CSVs and dashboard.

## 2026-12-11: empty spec cells of the ISSCC/JSSC rows filled from the local full text (batch 22)

`batch22_paperdb_fill.txt` fills 490 empty cells in 152 of the 190 ISSCC/JSSC full-text rows (TX 50, RX 64, TRX 38) from the
local ISSCC_PAPERDB / JSSC_PAPERDB text. The abstract-only ISSCC/JSSC rows (JSSC 2026, 2000-2005) are outside the databases.
Fill counts for the full-text rows, before -> after: TX Supply_V 15 -> 42 and Area 14 -> 36; RX Supply_V 27 -> 58 and Cpd 18 -> 37;
TRX Supply_V 8 -> 22 and ER 2 -> 19.

1. **Candidates.** A scratch scanner listed, for every empty spec column, the sentences in the row's source pages that hold a
   number with the column's unit. Each candidate was read in context. Sentences from neighbouring ISSCC papers (the Source
   page range plus one page often reaches the next paper) were rejected. So were simulated values, values from references,
   and generic statements.
2. **Rules.** Only empty cells were filled; differing existing values were kept (e.g. ISSCC2026_14.4 OMA stays at the 8 mW
   headline, with the 8.56 mW body value in Notes). Conditions go in Notes after `Spec (text):`. Derived numbers are marked
   as derived: per-lane area from die size / lanes, area from um dimensions, TX+RX sums, and per-block pJ/b from mW.
3. **Two corrections.** ISSCC2020_12.3 Modulation was changed from DP-16QAM to DP-32QAM, to match the 640 Gb/s point that the
   rate uses. JSSC2018_GarciaLopez Rate was changed from 100 to 90 Gb/s, because the SG13S TIA reaches 90 Gb/s NRZ and
   45 GBd PAM-4; 100 Gb/s is the G2 TIA in row -b.
4. **Tables in the text layer.** Five ISSCC comparison tables are readable as text. Their this-work columns were read, and
   `Table_checked` was set:
   - ISSCC2013_7.8 and 7.8-b (Fig. 7.8.6)
   - ISSCC2024_12.1 (Fig. 12.1.7; C-band)
   - ISSCC2026_14.2 (Fig. 14.2.6)
   - ISSCC2026_18.1 (Fig. 18.1.6)
   - ISSCC2026_23.6 had been read before.

   The other ISSCC tables and all JSSC tables are images.
5. **Verification.** `crosscheck.py` located every new number or explains it. 50 values went to `manual_checks.csv`:
   - derived areas and sums;
   - jitter given in fs and currents given in uA;
   - table cells;
   - band statements.

   Seven values that predate this batch were also checked and recorded: fs jitter (ISSCC2015_22.6, ISSCC2024_18.1,
   ISSCC2024_18.3, JSSC2024_Kwon), JSSC2011_Huang 29 mA/W, the JSSC2008_Liao decimal point lost in the PDF, and
   ISSCC2026_23.4 Baud. All 152 rows are `Full text (cross-checked)` again.

## 2026-12-11: DOIs for the ISSCC rows (batch 21)

The 81 ISSCC rows read from the local ISSCC database (79 papers, 2008-2026) had no DOI. `batch21_isscc_doi.txt` adds them,
found by Crossref bibliographic search (title + first author within the paper's year) and limited to ISSCC proceedings
records. Every match was checked for title, first author and session number; low title scores were only HTML/LaTeX markup in
Crossref titles. ISSCC2019_30.6 also got its full title and first author back (the text extraction had cut the title and put
the rest of it in Authors). Every row in the survey now has a DOI; Evidence is unchanged.

## 2026-12-11: OFC, ECOC, IEEE PTL and BCICTS at abstract level (batch 20)

1. **Discovery.** `scripts/discover_venues.py` gained four venues: IEEE Photonics Technology Letters is enumerated completely by
   ISSN; OFC and ECOC are searched with 33 electronic-circuit keywords (optical words would return every paper) and BCICTS with
   the existing keyword list. Titles must also name an electronic circuit. Result: 1,338 candidates in
   `data/candidates/optics_venues.csv` (OFC 593, PTL 483, ECOC 231, BCICTS 31), abstracts from OpenAlex.
2. **Screening** (`screen20_optics_venues.csv`): 189 include (3 already in the workbook from batch 19), 108 related (modules,
   transmission experiments with in-house ICs, DSP ASICs, platforms, invited overviews), 1,041 exclude (devices, PICs without
   electronics, network and DSP papers, RF photonics, and 107 repeated records: PTL call-for-papers notices printed in many issues,
   and OFC papers that Crossref lists twice, under an Optica and an IEEE DOI or as two Optica records; the Optica DOI is kept).
3. **Rows** (`batch20_optics_venues.txt`): 186 new rows (TX 76, RX 67, TRX 43), drafted by the abstract extractor and corrected
   by hand against each abstract (rate per I/Q tributary for coherent drivers and TIAs, symbol rates, VCSEL/laser bandwidths moved
   out of `BW_GHz`, electro-optic and opto-electric bandwidths into `EO_BW_GHz` / `OE_BW_GHz`, conditions in Notes). Evidence =
   Abstract only.
4. **Same_chip:** 33 conference/letter versions linked to the journal or circuits-conference row of the same chip (e.g.
   OFC2018_Ahmed - JSSC2019_Ahmed, ECOC2020_Raj - VLSI2019_Raj - JSSC2020_Raj); existing rows changed only in `Same_chip`.
5. **Batch 20b:** OFC2017_Choi power removed (abstract's 84 mW and 3.59 pJ/b disagree; kept in Notes).
6. **Gaps:** Crossref has no ECOC records for 2009, 2011, 2016 and 2022-2024; BCICTS starts in 2018 (BCTM and CSICS not searched).

## 2026-12-10: extended spec columns, OFC and MWTL papers (batches 18-19)

1. **New columns** (`scripts/schema.py`, inserted into the existing sheets by `python scripts/maint.py addcols`, which keeps every
   existing cell): all sheets `Supply_V`, `Baud_GBd`, `Table_checked`; TX `Load`, `Gain_dB`, `Gain_range_dB`, `THD_pct`,
   `EO_BW_GHz`, `Pout_dBm`, `RLM`, `Imod_mApp`, `Ibias_mA`, `Jitter_rms_ps`, `Jitter_pp_ps`; RX `TIA_type`, `Resp_AW`,
   `Gain_range_dB`, `OE_BW_GHz`, `Overload_dBm`, `Imax_mApp`, `DR_dB`, `THD_pct`, `GDV_ps`, `Vout_mVppd`, `Jitter_rms_ps`,
   `Jitter_pp_ps`; TRX `Ch_spacing_GHz`, `Shoreline_Gbps_mm`, `Areal_Gbps_mm2`, `Tuning_pJb`, `ER_dB`, `OMA_dBm`, `Laser_dBm`,
   `Link_margin_dB`, `Ch_loss_dB`, `Jitter_rms_ps`, `Clocking`, `FEC`, `Latency_ns`. `BW_GHz` is now defined as the electrical
   bandwidth. Plausible ranges were added to `validate.py` and the numeric columns to the dashboard axes.
2. **Batch 18** (`batch18_spec_columns.txt`, 129 rows / 413 cells): the new columns filled from sentences of the ISSCC/JSSC
   full-text rows that state them (supply, responsivity, TIA topology, driver load, THD, GDV, overload, dynamic range, jitter,
   channel spacing, link margin ...). Evidence levels were kept; conditions appended to Notes as `Spec (text): ...`.
   The comparison tables themselves are images in both local databases (no JSSC paper has table cells in its text layer), so
   `Table_checked` stays empty for these rows.
3. **Batch 19** (`batch19_ofc_fulltext.txt`, `screen19_ofc_folder.csv`): published papers among the user's local reference PDFs.
   Tables were read from page renders. New rows: OFC2023_Hecht (+`-b`), OFC2025_Parvizi (+`-b`, `-c`), OFC2026_Le (TRX) and
   MWTL2026_Xu; upgraded to full text: TCASI2026_Mishra, ESSCIRC2026_Yang, JLT2018_Moeneclaey. JSSC2019_Lakshmikumar was
   corrected to its Table I values (Zt 78 dBOhm at the reported bandwidth/noise point, THD 1.8 %, 106.25 Gb/s); the derived
   FoM (3527) now matches the paper's table. Four OFC papers (photonic MUX module, transmission experiment, DSP study, LPO system
   study) are `related`; a test-equipment white paper and a modulator-device paper were skipped. New venues OFC and MWTL.
4. **Normalisation:** 68 `PAM-4` spellings folded into `PAM4` (`schema.ALIASES`).

## 2026-12-10: other venues at abstract level (batch 17)

1. **Discovery.** `scripts/discover_venues.py` enumerated IEEE SSCL, OJ-SSCS, TCAS-I, TCAS-II, JLT and TMTT completely by ISSN
   on Crossref (2006-2026) and searched VLSI Symposium, CICC, ESSCIRC and A-SSCC proceedings with 28 keywords. A title prefilter
   (optical-link vocabulary; JLT and TMTT only when the title also names an electronic circuit) left 827 candidates in
   `data/candidates/other_venues.csv`; abstracts came from OpenAlex.
2. **Screening.** Every candidate was decided include / related / exclude from title and abstract
   (`data/curation/screen17_other_venues.csv`, also on the Screening sheet): 292 include, 77 related, 458 exclude. Burst-mode CDRs
   were included only when the paper states a PON/optical use; photonic ADC, microwave photonics, LiDAR, imaging and sensing were
   excluded.
3. **Values.** A draft extractor read rates, energies, sensitivities, gains, noise, process and integration from the abstracts;
   every draft was then reviewed by hand against its abstract (wrong units, prior-work numbers quoted in opening paragraphs,
   simulation-only values, scope mistakes). Result: `batch17_other_venues.txt` (292 new rows, Evidence = Abstract only) and
   `batch17b_other_venues_fixes.txt`.
4. **Same chip.** 50 conference / journal pairs were matched by first author, title and numbers (e.g. VLSI2019_Raj and
   JSSC2020_Raj, CICC2013_Su and TCASI2015_Su); existing ISSCC/JSSC rows received the reciprocal `Same_chip` link.
5. **Schema.** Venue list, ID prefixes, dashboard venue filter and plot markers were extended to the new venues.

## 2026-12-10: verification of the full-text values

1. `scripts/crosscheck.py` searched the source pages again for every number of every full-text row (with unit conversions such as
   mW to dBm). Values it could not find were decided by hand in `data/verification/manual_checks.csv` (derived from other numbers,
   survey convention, wavelength band, or taken from the companion paper).
2. Corrections from that pass: `batch15_verification_fixes.txt` (30 cells, e.g. JSSC2020_Raj wavelength, ISSCC2020_12.3 rate,
   wavelengths that the papers do not state cleared). `batch16_sensitivity_type.txt` set OMA / Avg / Not stated for every
   full-text sensitivity.
3. All 190 full-text rows with numbers are fully located and now carry `Full text (cross-checked)`.

## 2026-12-10: full-text pass (ISSCC 2008-2026, JSSC 2006-2025)

Source: the local full-text databases `ISSCC_PAPERDB` and `JSSC_PAPERDB` (read-only).

1. **Screening.** `scripts/discover.py` searched both corpora for optical-interface keywords (TIA, photodiode, VCSEL, modulator
   driver, silicon photonic, coherent, PON, visible-light ...). Each hit was decided include / related / exclude with a reason
   (Screening sheet: 226 include, 73 related, 258 exclude).
2. **Master workbook.** `scripts/make_master.py` created `xls/OpticalSurvey.xlsx` with one row per included paper and category,
   plus the JSSC 2026 and 2000-2005 rows of the earlier prototype (outside the full-text corpus).
3. **Extraction.** `scripts/cards.py` printed abstract / measurement / conclusion excerpts per batch; numbers were read from the
   paper text and written as patch files `data/curation/batch01` ... `batch12` (RX, then TX, then TRX, newest first), applied with
   `scripts/apply_patch.py`. Each value's conditions, bounds and caveats are in the row's Notes.
4. **Abstract-level rows.** `batch13_legacy_abstract.txt` filled the JSSC 2026 and 2000-2005 rows from titles and abstracts
   (Evidence = Abstract only) and replaced the prototype's Chinese placeholder notes.
5. **Normalisation.** `batch14_normalize.txt` plus `scripts/maint.py normalize`: spelling variants folded into the drop-down
   values, ISSCC2019_6.5 and JSSC2006_Analui power scopes clarified.

Row maintenance (with `scripts/maint.py`): duplicate rows created by garbled PDF titles were merged (JSSC2022_Bozorgi,
JSSC2019_Szilagyi) and rows renamed to their first author (JSSC2016_Brandl, JSSC2018_GarciaLopez, JSSC2011_Huang,
JSSC2018_Khafaji, JSSC2024_Kwon, JSSC2017_Hwang, JSSC2009_Schow, JSSC2022_Liao).

Removed from the data sheets:

- JSSC 2006 (EAM driver), JSSC 2007 (laser diode driver) and JSSC 2007 (TIA-limiting amplifier) by A. Maxim: IEEE notices of
  violation of publication principles (falsified data). Marked exclude in the Screening sheet.
- JSSC2011_Carusone: a scaling study of CMOS-integrated photodetectors without a receiver benchmark; moved to related.

Known extraction limits: ISSCC comparison tables and power breakdowns are images; JSSC PDFs from about 2006-2014 lost math-font
characters (minus signs, micro) in the text layer, so signs were restored only where unambiguous.

## 2026-10-21: prototype

JSSC-only CSV prototype with title-level screening of 179 papers; archived unchanged in `archive/prototype_2026-10-21/`
(local only since 2026-12-19, no longer in the repository).
