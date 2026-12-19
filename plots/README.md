These plots show the survey data at a glance. Click a plot to open the high-resolution png file; an svg version sits next to each one. Every plot shows one point per chip, so a conference paper and its journal version count once. Designs below 1 Gb/s per lane (mostly visible-light links) are left out. To choose your own axes and filters, use the [interactive dashboard](https://liangliang2001.github.io/optical-transceiver-survey/).

All plots are regenerated from the [master workbook](../xls/OpticalSurvey.xlsx) with `python scripts/build.py`. The numbers quoted below are from December 2026 (796 design points).

## Trends

**Lane Rate Trend Plot**: The plot below shows the progress in data rate per lane. The three fastest intensity-modulated, direct-detection (IM/DD) designs to date are averaged for each point (geometric mean). Transmitters and receivers stayed near 40 Gb/s from 2004 until the early 2010s. From 2016 to 2026 the average rose about 6x for transmitters (70 to 403 Gb/s) and receivers (49 to 296 Gb/s), and 7x for complete links (36 to 252 Gb/s). Multilevel signaling is a large part of this: 94 of the 102 IM/DD designs at 100 Gb/s and above use PAM. Coherent designs are left out because their rates are quoted per tributary or per wavelength.

<a href="lane_rate_trend.png"><img src="lane_rate_trend.png" width="500" /></a>

**Energy Trend Plot**: The same average for the three lowest-energy IM/DD designs at 25 Gb/s per lane and above. The large gains came before 2016. Since then the best transmitters improved 2.3x (0.43 to 0.18 pJ/b), the best receivers 1.5x (0.15 to 0.10 pJ/b) and the best links 3.9x (3.1 to 0.8 pJ/b), all less than the gain in lane rate. The lowest points often cover only part of the circuit, so treat this plot as a lower bound and not as the energy of a usable link.

<a href="energy_trend.png"><img src="energy_trend.png" width="500" /></a>

**Energy and Lane Rate vs. Year**: All designs behind the two trends.

<a href="energy_vs_year.png"><img src="energy_vs_year.png" width="700" /></a>

<a href="lane_rate_vs_year.png"><img src="lane_rate_vs_year.png" width="700" /></a>

## Transmitters

**TX Energy Plot**: Transmitter energy per bit versus lane rate, colored by optical device. At 25 Gb/s and above, the median is 1.3 pJ/b for microring modulators, 2.2 pJ/b for VCSELs, and 6.0 pJ/b for Mach-Zehnder and electro-absorption modulators. These medians do not rank the devices: a VCSEL is its own light source, while the modulators need a separate laser whose power is rarely counted, and ring tuning power is not always included. Check `Power_scope`, `Laser_incl` and `Tuning_incl` before comparing two points.

<a href="tx_energy_vs_rate.png"><img src="tx_energy_vs_rate.png" width="500" /></a>

**TX Swing and Extinction Ratio Plots**: Driver output swing and optical extinction ratio versus lane rate. Both depend on the modulator and on the bias point, so compare designs that use the same device.

<a href="tx_swing_vs_rate.png"><img src="tx_swing_vs_rate.png" width="500" /></a>

<a href="tx_er_vs_rate.png"><img src="tx_er_vs_rate.png" width="500" /></a>

## Receivers

**RX Energy Plot**: Receiver energy per bit versus lane rate, colored by what the receiver contains. At 25 Gb/s and above, the median is 1.3 pJ/b for a TIA or analog front end, 1.9 pJ/b for a full receiver with clock recovery, equalizer or ADC, and 3.3 pJ/b for coherent front ends.

<a href="rx_energy_vs_rate.png"><img src="rx_energy_vs_rate.png" width="500" /></a>

**RX Sensitivity Plot**: Sensitivity versus lane rate. The marker shows whether the paper quotes optical modulation amplitude (OMA) or average power; many papers do not say. Error-rate targets range from 1e-12 to FEC thresholds such as 2.4e-4, which alone moves the sensitivity of a noise-limited receiver by about 3 dB. The most sensitive designs at 10 Gb/s are mostly burst-mode receivers for passive optical networks, with error-rate targets near 1e-3.

<a href="rx_sensitivity_vs_rate.png"><img src="rx_sensitivity_vs_rate.png" width="500" /></a>

**TIA Noise Plot**: Integrated input-referred noise current versus bandwidth. Only 20 chips report both, and the spread is wide because photodiode capacitance, gain and process all differ.

<a href="rx_irn_vs_bw.png"><img src="rx_irn_vs_bw.png" width="500" /></a>

**TIA Figure of Merit Plot**: Transimpedance times bandwidth per unit of power, $FOM=Z_T \cdot BW/P$ (larger is better). It ignores noise, linearity and photodiode capacitance, and it favors designs with a limiting amplifier, so it is a first filter and not a ranking.

<a href="rx_tia_fom_vs_rate.png"><img src="rx_tia_fom_vs_rate.png" width="500" /></a>

## Links and transceivers

**Link Energy Plot**: Energy per bit of complete links versus lane rate, colored by platform. Some digital-signal-processor (DSP) entries include the DSP power and others report the analog part only.

<a href="trx_energy_vs_rate.png"><img src="trx_energy_vs_rate.png" width="500" /></a>

**Throughput Plot**: Aggregate throughput of one chip or link versus year. The highest value is 6.4 Tb/s from 64 lanes at 4.2 pJ/b (ISSCC 2026, paper 23.4).

<a href="trx_throughput_vs_year.png"><img src="trx_throughput_vs_year.png" width="500" /></a>
