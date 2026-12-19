# Optical Transceiver Performance Survey

*Published optical transmitters, receivers and links from 19 journals and conferences, 2000-2026*

**[Interactive dashboard](https://liangliang2001.github.io/optical-transceiver-survey/)** |
**[Plots](plots/README.md)** |
**[Short paper (PDF)](paper/optical_transceiver_survey.pdf)** |
**[Excel workbook](xls/OpticalSurvey.xlsx)**

This survey follows the idea of [B. Murmann's ADC Performance Survey](https://github.com/bmurmann/ADC-survey): one row per
published design point, with every design on the same axes.

<a href="plots/README.md"><img src="plots/lane_rate_trend.png" width="410" /></a>
<a href="plots/README.md"><img src="plots/energy_trend.png" width="410" /></a>

| | Design points | Distinct chips |
|---|---:|---:|
| TX: drivers and optical transmitters | 263 | 225 |
| RX: TIAs, front ends and receivers | 385 | 331 |
| TRX: complete links and transceivers | 148 | 122 |
| **Total (768 papers)** | **796** | **678** |

## Citation

For use in publications and presentations, please cite as follows:

```
@misc{optical_transceiver_survey,
   author = {Liang Zhao},
   title = {{Optical Transceiver Performance Survey 2000-2026}},
   note = {[Online]. Available: \url{https://github.com/liangliang2001/optical-transceiver-survey}}
}
```

## Before you compare two designs

- **Power scope differs.** `Power_scope` says which blocks the power covers. Laser and tuning power are excluded unless
  `Laser_incl` or `Tuning_incl` is `Y`.
- **Rate is per lane.** Power is per lane for TX and RX, and the total for TRX, where `Agg_Gbps` is the throughput of the
  whole link. Coherent drivers and TIAs are listed per I or Q path.
- **Sensitivity** is either OMA or average power (`Sens_type`), at the paper's own error-rate target (`Sens_BER`).
- **A blank cell** means the value is not reported or was not found. It never means zero.
- **Conference and journal versions** of one chip are linked by `Same_chip` and count once in the plots.

Values were extracted with the help of an AI assistant and checked by script against the papers. `Evidence` shows the status
of each row: 787 rows were read in full text and nine ECOC rows from abstracts only. No row has been marked as verified by a
person yet, so check the paper before you rely on a single number.

## Files

| Path | Content |
|---|---|
| `xls/OpticalSurvey.xlsx` | The master: TX, RX and TRX data, screening decisions and column definitions |
| `data/*.csv` | The same data as CSV files, with the column definitions in `field_dictionary.csv` |
| `docs/index.html` | The dashboard, which also works offline |
| `plots/`, `paper/` | Static plots with explanations, and the short paper |
| `scripts/` | The scripts that build everything from the workbook |

To rebuild after editing the workbook (Python 3.9+):

```
pip install openpyxl matplotlib
python scripts/build.py
```

## Contributing

Corrections and missing papers are welcome: please open an [issue](https://github.com/liangliang2001/optical-transceiver-survey/issues)
with the DOI and the value.

This is an independent project, not affiliated with IEEE or with the ADC survey. Reported numbers belong to the cited papers, and
no papers are redistributed. Released under the [MIT License](LICENSE).
