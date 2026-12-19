"""Single definition of the survey columns, shared by every script.

Each sheet of the master workbook (TX, RX, TRX) has the COMMON columns, then
its own performance columns, then the EVIDENCE columns.  A column is
(name, unit, description, kind) where kind is "num" (number), "txt" or an
enum list of suggested values (other values are allowed but flagged).

Conventions (Murmann-survey style: one row = one published design point):
  * Rate_Gbps is the per-lane line rate of the reported operating point.
  * Power_mW / Energy_pJb are per lane and only for the blocks in Power_scope.
  * A missing value means "not reported / not yet extracted", never zero.
  * Inequalities ("<1e-12", ">50") go into the text columns (BER, Notes);
    numeric columns hold the bound itself and the Notes say it is a bound.
"""

LINK_TYPES = ["IM/DD", "IM/DD-WDM", "Coherent", "Burst-mode", "FSO/VLC"]
TECH = ["CMOS", "FinFET", "SOI CMOS", "FD-SOI", "SiGe BiCMOS", "SiGe HBT", "InP", "GaN", "GaAs"]
INTEGRATION = ["Monolithic EPIC", "3D EIC/PIC", "2.5D", "Flip-chip", "Wire-bond", "Co-packaged",
               "Electrical test", "Monolithic PD"]
EVIDENCE = ["Full text (auto)", "Full text (cross-checked)", "Abstract only", "Human verified"]

# Venue -> ID prefix.  ISSCC and JSSC are read from the full text; the other venues were added
# from Crossref + abstracts (Evidence = Abstract only) and use <PREFIX><year>_<FirstAuthor> IDs.
VENUE_PREFIX = {"ISSCC": "ISSCC", "JSSC": "JSSC", "VLSI": "VLSI", "CICC": "CICC", "ESSCIRC": "ESSCIRC",
                "A-SSCC": "ASSCC", "SSCL": "SSCL", "OJSSCS": "OJSSCS", "TCAS-I": "TCASI", "TCAS-II": "TCASII",
                "JLT": "JLT", "TMTT": "TMTT", "MWTL": "MWTL", "OFC": "OFC",
                "ECOC": "ECOC", "PTL": "PTL", "BCICTS": "BCICTS", "RFIC": "RFIC", "IEDM": "IEDM"}
VENUES = list(VENUE_PREFIX)
JOURNALS = {"JSSC", "SSCL", "OJSSCS", "TCAS-I", "TCAS-II", "JLT", "TMTT", "MWTL", "PTL"}

COMMON = [
    ("ID", "", "Stable row ID: ISSCC<year>_<paper>, or <VENUE><year>_<FirstAuthor> for every other venue "
               "(e.g. RFIC or IEDM). Use -b, -c or 2, 3 for additional points.", "txt"),
    ("Venue", "", "Publication venue as listed in the conference or journal record", VENUES),
    ("Year", "", "Conference year / journal issue year", "num"),
    ("Paper", "", "ISSCC paper number (e.g. 18.2); blank for other venues", "txt"),
    ("DOI", "", "DOI without https://doi.org/", "txt"),
    ("Title", "", "Paper title", "txt"),
    ("Authors", "", "First author et al.", "txt"),
    ("Affiliation", "", "First affiliation", "txt"),
    ("Same_chip", "", "ID(s) of companion papers on the same chip (conference / journal versions), separated by ;", "txt"),
    ("Link_type", "", "IM/DD, IM/DD-WDM, Coherent, Burst-mode, FSO/VLC", LINK_TYPES),
    ("Technology", "", "Process family of the electronics", TECH),
    ("Node_nm", "nm", "Electronics process node", "num"),
    ("Supply_V", "V", "Supply voltage(s), e.g. 1.0/1.8", "txt"),
    ("Integration", "", "How electronics and optics are assembled for the measurement", INTEGRATION),
    ("Wavelength_nm", "nm", "Optical wavelength (850, 1310, 1550 ...)", "num"),
    ("Modulation", "", "NRZ, PAM4, PAM8, Duobinary, QPSK, 16QAM, OOK ...", "txt"),
    ("Lanes", "", "Number of lanes / wavelengths on the chip", "num"),
    ("Rate_Gbps", "Gb/s", "Per-lane data rate of the reported operating point", "num"),
    ("Baud_GBd", "GBd", "Symbol rate of the reported operating point (= Rate for NRZ)", "num"),
]

TX = [
    ("TX_scope", "", "Driver | TX (driver+SER/FFE/clocking) | Optical TX (EIC+PIC) | DAC+Driver",
     ["Driver", "TX", "Optical TX", "DAC+Driver"]),
    ("Device", "", "Optical device driven", ["VCSEL", "DML", "EML/EAM", "MZM", "Segmented MZM", "MRM", "IQ-MZM",
                                             "LED", "Laser diode"]),
    ("Driver_type", "", "Linear / limiting / DAC-based / segmented / distributed / pre-emphasis", "txt"),
    ("Load", "", "Load the driver is specified into (e.g. 50 Ohm SE, 100 Ohm diff, MRM ~fF, VCSEL)", "txt"),
    ("Swing_Vppd", "Vppd", "Electrical output swing, differential peak-to-peak (note if single-ended)", "num"),
    ("Gain_dB", "dB", "Small-signal gain (linear drivers)", "num"),
    ("Gain_range_dB", "dB", "Gain / swing control range", "num"),
    ("THD_pct", "%", "Total harmonic distortion at the stated swing (condition in Notes)", "num"),
    ("BW_GHz", "GHz", "Electrical 3-dB bandwidth of the driver / TX", "num"),
    ("EO_BW_GHz", "GHz", "Electro-optical 3-dB bandwidth with the optical device", "num"),
    ("ER_dB", "dB", "Optical extinction ratio", "num"),
    ("OMA_dBm", "dBm", "Optical modulation amplitude", "num"),
    ("Pout_dBm", "dBm", "Average optical output power", "num"),
    ("TDECQ_dB", "dB", "TDECQ (PAM4)", "num"),
    ("RLM", "", "Ratio of level mismatch (PAM4)", "num"),
    ("Imod_mApp", "mApp", "Laser / VCSEL modulation current", "num"),
    ("Ibias_mA", "mA", "Laser / VCSEL bias current", "num"),
    ("Jitter_rms_ps", "ps", "Output RMS jitter (electrical or optical, in Notes)", "num"),
    ("Jitter_pp_ps", "ps", "Output peak-to-peak (or total) jitter", "num"),
    ("Equalization", "", "FFE taps, pre-emphasis, nonlinear EQ ...", "txt"),
    ("Power_mW", "mW", "Power per lane for the blocks in Power_scope", "num"),
    ("Energy_pJb", "pJ/b", "Energy per bit per lane, as reported (or Power/Rate)", "num"),
    ("Power_scope", "", "What Power/Energy includes", "txt"),
    ("Laser_incl", "", "Laser / light-source power included in Energy?", ["Y", "N", "NA"]),
    ("Tuning_incl", "", "Thermal tuning / wavelength locking power included?", ["Y", "N", "NA"]),
    ("Area_mm2", "mm2", "Active area per lane", "num"),
    ("BER", "", "BER criterion / measured BER of the reported point", "txt"),
]

RX = [
    ("RX_scope", "", "TIA | AFE (TIA+LA/CTLE) | RX (AFE+CDR/DFE/DEMUX) | RX+ADC/DSP | Coherent AFE",
     ["TIA", "AFE", "RX", "RX+ADC/DSP", "Coherent AFE"]),
    ("TIA_type", "", "TIA topology and input (shunt-feedback, RGC, CG, inverter, TW/distributed, integrating; SE/diff)", "txt"),
    ("PD", "", "Photodetector used in the measurement", ["External PIN", "Ge PD", "SiGe PD", "Si PD", "APD",
                                                          "SPAD", "MSM", "Schottky PD", "Electrical test"]),
    ("Cpd_fF", "fF", "PD (input) capacitance", "num"),
    ("Resp_AW", "A/W", "PD responsivity used for the optical numbers", "num"),
    ("Zt_dBOhm", "dBOhm", "Transimpedance gain (maximum)", "num"),
    ("Gain_range_dB", "dB", "Transimpedance / gain control range", "num"),
    ("BW_GHz", "GHz", "Electrical 3-dB bandwidth (with PD capacitance or its model)", "num"),
    ("OE_BW_GHz", "GHz", "Optical-to-electrical 3-dB bandwidth with the photodiode", "num"),
    ("IRN_uArms", "uArms", "Integrated input-referred noise current", "num"),
    ("IRN_pA_rtHz", "pA/rtHz", "Average input-referred noise current density", "num"),
    ("Sens_dBm", "dBm", "Optical sensitivity", "num"),
    ("Sens_type", "", "OMA or average power; Not stated = the paper does not say", ["OMA", "Avg", "Not stated"]),
    ("Sens_BER", "", "Error-rate criterion of Sens_dBm (e.g. 1e-12, 2.4e-4)", "txt"),
    ("Overload_dBm", "dBm", "Optical overload (maximum input power)", "num"),
    ("Imax_mApp", "mApp", "Maximum input current (overload or linear range, in Notes)", "num"),
    ("DR_dB", "dB", "Dynamic range", "num"),
    ("THD_pct", "%", "Total harmonic distortion at the stated input / output (condition in Notes)", "num"),
    ("GDV_ps", "ps", "Group-delay variation (+/- value) over the bandwidth", "num"),
    ("Vout_mVppd", "mVppd", "Output swing, differential peak-to-peak", "num"),
    ("Jitter_rms_ps", "ps", "Output RMS jitter", "num"),
    ("Jitter_pp_ps", "ps", "Output peak-to-peak (or total) jitter", "num"),
    ("Equalization", "", "CTLE / FFE / DFE / IIR ...", "txt"),
    ("Power_mW", "mW", "Power per lane for the blocks in Power_scope", "num"),
    ("Energy_pJb", "pJ/b", "Energy per bit per lane, as reported (or Power/Rate)", "num"),
    ("Power_scope", "", "What Power/Energy includes", "txt"),
    ("Area_mm2", "mm2", "Active area per lane", "num"),
    ("BER", "", "BER criterion / measured BER", "txt"),
]

TRX = [
    ("Platform", "", "VCSEL | SiPh-MRM | SiPh-MZM | EAM | Coherent DSP | PAM4 DSP | LED/PD | Monolithic EPIC",
     ["VCSEL", "SiPh-MRM", "SiPh-MZM", "EAM", "Coherent DSP", "PAM4 DSP", "PAM4 retimer", "LED/PD",
      "Monolithic EPIC", "DML"]),
    ("TX_device", "", "Optical TX device", "txt"),
    ("RX_PD", "", "Photodetector", "txt"),
    ("WDM_ch", "", "Wavelengths per fiber (1 if none)", "num"),
    ("Ch_spacing_GHz", "GHz", "WDM channel spacing", "num"),
    ("Agg_Gbps", "Gb/s", "Aggregate throughput of the chip / link", "num"),
    ("Shoreline_Gbps_mm", "Gb/s/mm", "Bandwidth density per mm of chip edge (shoreline)", "num"),
    ("Areal_Gbps_mm2", "Gb/s/mm2", "Bandwidth density per mm2 of chip area", "num"),
    ("Energy_pJb", "pJ/b", "Link energy per bit (TX+RX), as reported", "num"),
    ("Power_mW", "mW", "Total power for the blocks in Power_scope", "num"),
    ("Power_scope", "", "What Power/Energy includes", "txt"),
    ("Laser_incl", "", "Laser power included?", ["Y", "N", "NA"]),
    ("Tuning_incl", "", "Thermal tuning power included?", ["Y", "N", "NA"]),
    ("TX_pJb", "pJ/b", "TX-side energy per bit", "num"),
    ("RX_pJb", "pJ/b", "RX-side energy per bit", "num"),
    ("Tuning_pJb", "pJ/b", "Thermal tuning / wavelength locking energy per bit", "num"),
    # TX / RX analog front-end performance of the transceiver (measured unless Notes say simulated or design)
    ("TX_Swing_Vppd", "Vppd", "TX side: driver output swing, differential peak-to-peak (Notes say if single-ended)", "num"),
    ("TX_BW_GHz", "GHz", "TX side: driver / TX front-end 3-dB bandwidth (electrical, or E/O with the modulator; which one in Notes)", "num"),
    ("RX_Zt_dBOhm", "dBOhm", "RX side: transimpedance gain of the TIA / RX front end", "num"),
    ("RX_BW_GHz", "GHz", "RX side: RX front-end 3-dB bandwidth (electrical, or O/E with the PD; which one in Notes)", "num"),
    ("RX_IRN_uArms", "uArms", "RX side: integrated input-referred noise current", "num"),
    ("RX_IRN_pA_rtHz", "pA/rtHz", "RX side: average input-referred noise current density", "num"),
    ("RX_Cpd_fF", "fF", "RX side: PD (input) capacitance", "num"),
    ("Sens_dBm", "dBm", "RX sensitivity in the link", "num"),
    ("Sens_type", "", "OMA or average power; Not stated = the paper does not say", ["OMA", "Avg", "Not stated"]),
    ("ER_dB", "dB", "TX extinction ratio in the link", "num"),
    ("OMA_dBm", "dBm", "TX optical modulation amplitude", "num"),
    ("Laser_dBm", "dBm", "Laser power per wavelength into the chip / link", "num"),
    ("Link_margin_dB", "dB", "Optical link margin at the BER target", "num"),
    ("Ch_loss_dB", "dB", "Channel loss supported (electrical host channel at Nyquist or optical loss; which one in Notes)", "num"),
    ("Jitter_rms_ps", "ps", "TX output RMS jitter", "num"),
    ("Clocking", "", "Forwarded clock / CDR / PLL / mesochronous ...", "txt"),
    ("FEC", "", "FEC used or assumed (none, KP4, iFEC, ...)", "txt"),
    ("Latency_ns", "ns", "Link latency", "num"),
    ("Reach", "", "Fiber / channel used (e.g. 2 m SMF, 10 km, 1 m free space)", "txt"),
    ("Area_mm2", "mm2", "Area per lane (TX+RX)", "num"),
    ("BER", "", "BER criterion / measured BER", "txt"),
]

EVID = [
    ("Table_checked", "", "Where the paper's performance / comparison table was read (e.g. Table I, Fig. 7.6.6); No table = the paper has none", "txt"),
    ("Source", "", "PaperDB file + pages (or URL) the numbers were read from", "txt"),
    ("Evidence", "", "Full text (auto) = read from full text by the curator; Full text (cross-checked) = every number also located in the source pages by scripts/crosscheck.py; Human verified = checked by a person", EVIDENCE),
    ("Notes", "", "Conditions, bounds, caveats", "txt"),
]

SHEETS = {"TX": COMMON + TX + EVID, "RX": COMMON + RX + EVID, "TRX": COMMON + TRX + EVID}

# TRX front-end columns -> the TX / RX column with the same quantity; the checkers use its units and ranges.
AFE_BASE = {"TX_Swing_Vppd": "Swing_Vppd", "TX_BW_GHz": "BW_GHz", "RX_Zt_dBOhm": "Zt_dBOhm", "RX_BW_GHz": "BW_GHz",
            "RX_IRN_uArms": "IRN_uArms", "RX_IRN_pA_rtHz": "IRN_pA_rtHz", "RX_Cpd_fF": "Cpd_fF"}
NUMERIC = {s: {c[0] for c in cols if c[3] == "num"} for s, cols in SHEETS.items()}


def columns(sheet: str) -> list[str]:
    return [c[0] for c in SHEETS[sheet]]


# Spellings that are folded into the suggested values by `maint.py normalize` (sheet, column): {old: new}.
ALIASES = {
    ("TX", "TX_scope"): {"Optical TX (EIC+PIC)": "Optical TX", "TX (driver+SER/FFE/clocking)": "TX"},
    ("TX", "Device"): {"EAM": "EML/EAM"},
    ("RX", "PD"): {"SiGe microring PD": "SiGe PD"},
    ("TRX", "Platform"): {"PAM4 retimer (analog/mixed-signal)": "PAM4 retimer", "Electrical SCM TRX": "DML"},
    ("*", "Modulation"): {"PAM-4": "PAM4", "PAM-4/NRZ": "PAM4/NRZ", "PAM-8/PAM-4": "PAM8/PAM4", "PAM-4/16QAM": "PAM4/16QAM",
                          "PAM-4/OFDM/OOK": "PAM4/OFDM/OOK", "PAM-4/DMT": "PAM4/DMT"},
    ("*", "Laser_incl"): {"Yes": "Y", "No": "N"},
    ("*", "Tuning_incl"): {"Yes": "Y", "No": "N"},
}


# Derived figures of merit computed by build.py (never typed in the workbook).
DERIVED = {
    "TX": [("Group", "", "Colour group of the plots (VCSEL / Microring / MZM-EAM / other device)"),
           ("Energy_calc_pJb", "pJ/b", "Energy_pJb, else Power_mW / Rate_Gbps"),
           ("Energy_basis", "", "reported or Power/Rate")],
    "RX": [("Group", "", "Colour group of the plots (TIA-AFE / full RX / coherent / scope not stated)"),
           ("Energy_calc_pJb", "pJ/b", "Energy_pJb, else Power_mW / Rate_Gbps"),
           ("Energy_basis", "", "reported or Power/Rate"),
           ("FoM_TIA", "Ohm*GHz/mW", "10^(Zt_dBOhm/20) * BW_GHz / Power_mW (TIA/AFE scope only)")],
    "TRX": [("Group", "", "Colour group of the plots (VCSEL / silicon photonics / DSP-based / other platform)"),
            ("Energy_calc_pJb", "pJ/b", "Energy_pJb, else Power_mW / Agg_Gbps"),
            ("Energy_basis", "", "reported or Power/Agg")],
}
for _s in DERIVED:
    DERIVED[_s] += [("Primary", "", "Y = row represents its chip; N = another version (Same_chip) of a chip represented by another row"),
                    ("Duplicate_of", "", "For Primary = N: the ID that represents the chip")]
