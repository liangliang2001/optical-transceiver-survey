# Curation log

## 2026-10-21 — Annual 2026–2020 first pass

Collected 2988 publisher-deposited JSSC metadata records across seven annual queries. Screened 142 keyword-matched titles; retained 49 DOI-unique rows (42 core, 2 scope review, 5 related), with 93 out-of-scope decisions retained in a separate CSV. Annual counts and the reproducible search limits are in [search_protocol.md](search_protocol.md).

Added 9 papers and 11 performance rows: RX +6, TX +2, TRX +3. Totals are RX13 / TX7 / TRX6 (19 papers including two legacy 2018 examples). Existing measured values were retained; missing in-range author metadata was filled from publisher-deposited records. All lists are sorted newest first. Human status remains pending for every literature row.

| Paper | Evidence | Selected data / limits |
| --- | --- | --- |
| 2026 Si APD RX, 10.1109/JSSC.2026.3654962 | [Yonsei abstract](https://yonsei.elsevierpure.com/en/publications/25-gbs-850-nm-monolithic-optical-receiver-with-a-si-apd-bias-cont/) | 25 Gb/s, 28 nm, 850 nm; no unverified sensitivity/power entered. |
| 2026 EAM TRX, 10.1109/JSSC.2026.3655295 | [IEEE abstract](https://ieeexplore.ieee.org/document/11404735/) | Separate RX/TX/TRX rows; 56 Gb/s NRZ, 1.8-Vpp TX, ER3.5 dB, RX OMA−11 dBm at BER<1e−12. Link2.8 pJ/b stays in notes pending external-light-engine power audit. |
| 2025 VCSEL TX, 10.1109/JSSC.2025.3552590 | [HKUST abstract](https://researchportal.hkust.edu.hk/en/publications/a-56-gbs-pam-4-vcsel-transmitter-with-piecewise-compensation-sche/) | 56 Gb/s PAM4, 40 nm, reported2.05 pJ/b; included blocks remain a manual check. |
| 2024 FSO RX, 10.1109/JSSC.2023.3347758 | [Korea University abstract](https://pure.korea.ac.kr/en/publications/a-10-gbs-wireline-receiver-using-linear-baud-rate-cdr-and-analog-/) | 10 Gb/s, BER1e−11, RX3.8 pJ/b; external PD/TIA inclusion unverified. |
| 2024 FPWM TRX, 10.1109/JSSC.2024.3372434 | [KAIST abstract](https://pure.kaist.ac.kr/en/publications/a-26-gbs-framed-pulsewidth-modulation-transceiver-for-extended-re/) | 26 Gb/s, 28 nm; 262 mW is per electrical lane, not total chip or optical system power. No absolute sensitivity invented from relative gain. |
| 2022 SiGe RX AFE, 10.1109/JSSC.2021.3094995 | [Pavia abstract](https://iris.unipv.it/handle/11571/1451913) | 50 Gb/s, 55 nm, BW27 GHz, AFE56 mW; sensitivity−7.5 dBm OMA at PD differs from−2.3 dBm at fiber. Gain left blank due to ambiguous unit typography. |
| 2021 duobinary RX, 10.1109/JSSC.2021.3064248 | [Author thesis Ch.3](https://www.ideals.illinois.edu/items/118617/bitstreams/389308/data.pdf), [author-group bibliography](https://icsg.csl.illinois.edu/chipgallery/) | 16 Gb/s, 65 nm, BW4 GHz, OMA−11.6 dBm at BER<1e−12, 11.2 mW /0.7 pJ/b. Journal measurement audit pending. |
| 2021 integrating RX, 10.1109/JSSC.2020.3025051 | [Author summary](https://radi.research.mcgill.ca/research.html), [thesis Ch.5/Table5.1](https://radi.research.mcgill.ca/PhDfinal.pdf) | 22 Gb/s, 65 nm, core31.6 mW /1.43 pJ/b; sensitivity−6.2 dBm OMA excludes optical path loss. Four subreceivers serve one stream. Total87.6 mW is a different power scope. |
| 2020 laser-forwarded TRX, 10.1109/JSSC.2020.2968764 | [Author thesis Ch.4](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2020/Archive/EECS-2020-195.pdf) | 10 Gb/s BPSK, 45 nm; reported2.3 pJ/b remains notes-only until journal power boundaries are checked. |

Excel now includes the Chinese literature review sheet, yellow manual-status/comment columns, a status dropdown, frozen headers, native filtering, annual counts and preserved performance summary chart. Metadata-only papers are not presented as measurement-checked. Workbook, CSV and dashboard counts are synchronized; static plots are regenerated from canonical performance data with matplotlib for this pass.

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


## 2026-10-21：扩展至 2000 年

逐年筛选 2019–2000，新增 130 篇，累计 179 篇 DOI 唯一文献/候选。累计 138 核心、9 范围待核、32 相关组件。Excel 按 2026→2000 逆序，保留 C/G 人工字段及原性能记录。新增 10 条性能记录后为 RX20 / TX9 / TRX7，共 36 条、29 篇论文。

新增性能的直接证据与范围：

- JSSC2019-25G-APD-BURST-RX — [直接来源](https://www.mics.caltech.edu/wp-content/uploads/2019/06/Xavier-JSSC-June-2019.pdf)。PRBS7 sensitivity selected. PRBS31 gives -15.3-dBm OMA, a different condition. Reported reconfiguration2.24ns and dynamic range5dB. No exact minimum BER inferred from <1e-12. Checked2026-10-21; human review pending.

- JSSC2018-12G-DFE-RX — [直接来源](https://experts.illinois.edu/en/publications/a-12-gbs-168-dbm-oma-sensitivity-23-mw-optical-receiver-in-65-nm-/)。Paper reports -16.8-dBm OMA, but abstract does not give its BER criterion. Numeric sensitivity withheld until that condition is verified. Checked2026-10-21; human review pending.

- JSSC2017-25G-INTEGRATING-RX — [直接来源](https://scholar.nycu.edu.tw/en/publications/a-25-gbs-113-pjb-108-dbm-input-sensitivity-optical-receiver-in-40/)。Selected17-GHz PD yields -10.8dBm;9-GHz PD yields -7.2dBm at BER<1e-12. PD bandwidth is not entered as RX bandwidth. Do not combine the two PD sensitivity conditions. Checked2026-10-21; human review pending.

- JSSC2013-24G-DOUBLE-SAMPLING-RX — [直接来源](https://authors.library.caltech.edu/records/5jjxp-hbj47)。Selected24-Gb/s optical point. Abstract sensitivity is better than -4.7dBm, but BER criterion is not stated there. Peak0.36pJ/b is at20Gb/s, so numeric24-Gb/s energy stays blank. Electrical160-uA sensitivity uses an on-chip PD emulator. Checked2026-10-21; human review pending.

- JSSC2009-3G-SELF-COMP-TIA — [直接来源](https://ir.lib.nycu.edu.tw/items/dc9a0e19-f7fb-49f5-8191-2a8e063a3a9a)。Reported differential transimpedance3.5kOhm is retained here, not relabeled dBOhm. Abstract BER exponent is corrupted; no numeric sensitivity/BER imported. Test pattern is PRBS31. Checked2026-10-21; human review pending.

- JSSC2005-3G-MONOLITHIC-PD-RX — [直接来源](https://research.utwente.nl/en/publications/a-3-gbs-optical-detector-in-standard-cmos-for-850-nm-optical-comm/)。Abstract reports BER<1e-11 for25-uW peak-to-peak optical input. No conversion to average-power/OMA sensitivity is made. Power and energy remain blank pending measurement sections. Checked2026-10-21; human review pending.

- JSSC2000-0P25G-OPTOCOUPLER-RX — [直接来源](https://researchportal.vub.be/en/publications/asynchronous-250-mbits-optical-receivers-with-integrated-detector/)。250Mb/s converted to0.25Gb/s per channel. Ten physical channels include one reference, leaving nine data channels.20-uW average light input is not entered as sensitivity because BER criterion is absent. Energy not derived from power. Checked2026-10-21; human review pending.

- JSSC2016-20G-NONLINEAR-VCSEL-TX — [直接来源](https://www.mics.caltech.edu/wp-content/uploads/2017/09/Raj_Monge_JSSC16.pdf)。Sec.VI20-Gb/s PRBS15 equalized optical eye:ER2.1dB,OMA0.9dBm.0.77pJ/b excludes QLL and PRBS15. Driver output stage5.5mA@2.5V and other EQ1.6mA@1V; no complete-clocked-TX energy claimed. Checked2026-10-21; human review pending.

- JSSC2003-10G-LASER-MOD-DRIVER — [直接来源](https://www.seas.ucla.edu/brweb/papers/Journals/G%26RDec03_2.pdf)。Driver prototype supports100mA into25-Ohm laser load or2Vpp into50-Ohm modulator load. Independent limiting amplifier is150mW/50dB/9.4GHz, not an optical TIA. Energy is not back-calculated. Checked2026-10-21; human review pending.

- JSSC2008-16G-VCSEL-TRX — [直接来源](https://people.engr.tamu.edu/spalermo/docs/16G_vcsel_xcvr_palermo_jssc_2008.pdf)。Sec.VI reports129mW at16Gb/s and8.1mW/(Gb/s). Numeric total energy withheld until VCSEL supply boundary is checked. No TX/RX energy inferred from the45%/55% power split. Checked2026-10-21; human review pending.

三项 2002 卷号校正和三条 IEEE 出版原则声明见文献清单；声明条目未录入性能表。未逐篇完成全文测量核查，人工状态继续为待人工检查。


## 2026-10-21：待核查文献归入三张分类表

按用户要求，将全部 179 篇文献/候选归入 RX、TX、TRX，跨领域论文在相应多张表中出现。RX116、TX73、TRX41，总计230行；原36条部分性能记录保留，新增194条留空性能行。辅助组件按系统用途归类，保留原scope；通用平台/技术文章可跨类，光网络控制和通用时钟暂归TRX，分类仍可人工修正。每行附题名线索、待核查项、出版社链接、人工状态与意见栏。出版声明继续显式标记，不进入性能基准。未从题名推算/复制数值性能。DOI唯一清单保留，原performance_ids继续只对应已录入部分性能的记录。
