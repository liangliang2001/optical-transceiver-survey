# Curation log

## 2026-10-21 — First expansion batch

Added 3 distinct JSSC papers and 4 domain records. Current totals: RX 7, TX 5, TRX 3; 10 distinct DOIs. Existing measurement values were retained. Journal volume year, rather than DOI year, determines `year`.

| Paper DOI | Records | Evidence reviewed | Remaining checks |
| --- | --- | --- | --- |
| [10.1109/JSSC.2022.3218558](https://doi.org/10.1109/JSSC.2022.3218558) | RX: `JSSC2023-112G-TIA` | Author manuscript, Sec. VI, Table II and Fig. 25(a). Selected point uses OMA and SER, without on-scope equalization. | Other rates/PD variants need separate observations before inclusion. |
| [10.1109/JSSC.2022.3210906](https://doi.org/10.1109/JSSC.2022.3210906) | TX: `JSSC2023-100G-MOSCAP-TX` | Author-hosted paper, abstract, Sec. V, Figs. 13–14 and Table II. Electronics energy excludes the external optical source/amplifier. | Normalize optical output reference plane before comparing OMA. |
| [10.1109/JSSC.2025.3600662](https://doi.org/10.1109/JSSC.2025.3600662) | RX: `JSSC2026-50G-VCSEL-RX`; TRX: `JSSC2026-50G-VCSEL-TRX` | Publisher title/abstract; 2026 journal metadata. | Full text needed for link-energy inclusion, sensitivity power definition, process and test pattern. Title-only link energy remains in notes. |

### Primary evidence

- Patel et al.: [author-hosted manuscript](https://www.eecg.utoronto.ca/~dr.patel/pdf/pubs/Patel_JSSC_2022.pdf), PDF pp. 10–11 for the selected sensitivity and power boundaries. [Publisher-deposited metadata](https://api.crossref.org/works/10.1109%2FJSSC.2022.3218558) confirms JSSC 58(3), 771–784, March 2023.
- Hashemi Talkhooncheh et al.: [Caltech-hosted paper](https://www.mics.caltech.edu/wp-content/uploads/2023/11/A_100-Gb_s_PAM4_Optical_Transmitter_in_a_3-D-Integrated_SiPh-CMOS_Platform_Using_Segmented_MOSCAP_Modulators.pdf), journal pp. 39–41. [University repository abstract](https://eprints.soton.ac.uk/474925/) and [publisher-deposited metadata](https://api.crossref.org/works/10.1109%2FJSSC.2022.3210906) provide corroborating bibliographic information.
- Krishnamurthy et al.: [IEEE Xplore](https://ieeexplore.ieee.org/document/11153795/) / [publisher abstract indexed at IEEE's staging host](https://xplorestaging.ieee.org/document/11153795). [Publisher-deposited metadata](https://api.crossref.org/works/10.1109%2FJSSC.2025.3600662) confirms JSSC 61(5), 2086–2101, May 2026. Abstract text was available through web search; the article page did not provide directly retrievable full text during this batch.

### Data handling

- Added optional RX `sensitivity_ser`. Keep BER and SER thresholds in distinct fields; one selected sensitivity point uses one error metric. The validator accepts either metric and rejects an ambiguous dual threshold.
- Numeric fields contain measured/reported values for their stated scope. Unverified values stay empty; no missing energy was backfilled from a different circuit block.
- `Measurement sections checked` means the cited measurement sections were inspected. It does not assert a complete audit of the entire paper.
- CSV files remain authoritative. The workbook, dashboard and plots were synchronized for this batch. `scripts/build.py` regenerates the dashboard and plots; it does not rebuild Excel.
- This batch's static SVG/PNG previews were exported from the dashboard with the bundled browser/SVG renderer because matplotlib was unavailable locally. The documented matplotlib build remains available in environments with that dependency.

### Candidate for a later batch

[10.1109/JSSC.2021.3110088](https://doi.org/10.1109/JSSC.2021.3110088), JSSC 57(1), 44–53 (2022): metadata identified for a 100-Gb/s PAM-4 optical receiver. Performance data was deferred until its publisher abstract or author manuscript can be inspected directly.
