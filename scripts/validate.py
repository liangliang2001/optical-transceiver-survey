#!/usr/bin/env python3
"""Check RX/TX/TRX evidence tables; DOI repetition across datasets is intentional."""
from pathlib import Path
import csv, re, math, sys
ROOT = Path(__file__).resolve().parents[1]
FILES = {'RX':'receiver_survey.csv','TX':'transmitter_survey.csv','TRX':'transceiver_survey.csv'}
REQUIRED = {'id','title','doi','year','venue','per_lane_rate_gbps','source_url','review_status'}
NUMERIC = {'year','process_nm','lanes','per_lane_rate_gbps','bandwidth_ghz','transimpedance_db_ohm','gain_range_db','irn_ua_rms','irn_pa_sqrt_hz',
           'sensitivity_dbm','sensitivity_ber','sensitivity_ser','min_ber','wide_low_ber_range_db','power_mw','energy_pj_bit','driver_swing_vpp',
           'optical_oma_dbm','extinction_ratio_db','tdecq_db','rlm_jitter_level','jitter_ps_rms','tx_max_lane_rate_gbps',
           'rx_max_lane_rate_gbps','total_energy_pj_bit','total_power_mw','optical_ber','link_loss_db'}
SIGNED = {'sensitivity_dbm','optical_oma_dbm','transimpedance_db_ohm'}

def read_csv(which):
    with (ROOT/'data'/FILES[which]).open(newline='',encoding='utf-8-sig') as f: return list(csv.DictReader(f))

def check():
    issues=[]
    for section in FILES:
        rows=read_csv(section)
        if not rows: issues.append(f'{section}: dataset empty'); continue
        missing=REQUIRED-set(rows[0])
        if missing: issues.append(f'{section}: missing columns {sorted(missing)}'); continue
        ids=set(); dois=set()
        for i,r in enumerate(rows,2):
            pref=f'{section}:{i}'
            for key in REQUIRED:
                if not (r.get(key) or '').strip(): issues.append(f'{pref}: missing {key}')
            rid=r.get('id','').strip()
            if rid in ids: issues.append(f'{pref}: duplicate ID {rid}')
            ids.add(rid)
            doi=r.get('doi','').strip().lower().removeprefix('https://doi.org/')
            if doi in dois: issues.append(f'{pref}: duplicate DOI within same {section} dataset: {doi}; use variant IDs and add a variant field when needed')
            dois.add(doi)
            if not re.fullmatch(r'10\.\d{4,9}/\S+',doi): issues.append(f'{pref}: invalid DOI {doi}')
            if not r.get('source_url','').startswith('https://'): issues.append(f'{pref}: source_url should be HTTPS')
            for k,v in r.items():
                if k not in NUMERIC or not v: continue
                try:
                    x=float(v)
                    if not math.isfinite(x): raise ValueError()
                    if k not in SIGNED and x<=0: issues.append(f'{pref}: {k} must be >0')
                except ValueError: issues.append(f'{pref}: invalid numeric {k}={v}')
            if r.get('sensitivity_dbm') and not (r.get('sensitivity_ber') or r.get('sensitivity_ser')):
                issues.append(f'{pref}: optical sensitivity requires BER or SER threshold')
            if r.get('sensitivity_ber') and r.get('sensitivity_ser'):
                issues.append(f'{pref}: one sensitivity point cannot use both BER and SER thresholds')
            for threshold in ('sensitivity_ber','sensitivity_ser'):
                if r.get(threshold):
                    try:
                        if float(r[threshold]) > 1: issues.append(f'{pref}: {threshold} must be <=1')
                    except ValueError: pass  # Numeric validation above reports the malformed value.
            if r.get('energy_pj_bit') and not r.get('energy_scope'): issues.append(f'{pref}: energy requires energy_scope')
            if r.get('power_mw') and not r.get('power_scope'): issues.append(f'{pref}: power requires power_scope')
            if r.get('bandwidth_ghz') and not r.get('bandwidth_qualifier'): issues.append(f'{pref}: BW requires qualifier')
            if r.get('tdecq_db') and not r.get('tdecq_qualifier'): issues.append(f'{pref}: TDECQ requires qualifier')
            if r.get('total_energy_pj_bit') and 'TRX'==section and not r.get('power_scope'): issues.append(f'{pref}: total energy requires scope')
    return issues

if __name__=='__main__':
    issues=check()
    if issues: print('\n'.join('ERROR: '+x for x in issues)); sys.exit(1)
    print('PASS: 3 datasets validated:',', '.join(f'{k}={len(read_csv(k))}' for k in FILES), '(cross-type DOI sharing is allowed)')
