#!/usr/bin/env python3
"""Build single-file, zero-dependency dashboard and publication-ready SVG/PNG previews."""
from pathlib import Path
import csv, json
from validate import check,FILES,ROOT,NUMERIC
DOCS=ROOT/'docs'; PLOTS=ROOT/'plots'

def read_all():
    data={}
    for section,filename in FILES.items():
        with (ROOT/'data'/filename).open(newline='',encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
        for r in rows:
            for key in NUMERIC & r.keys():
                r[key] = float(r[key]) if r.get(key) else None
                if r[key] is not None and r[key].is_integer(): r[key]=int(r[key])
        data[section]=rows
    return data

HTML=r'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="Auditable JSSC Optical TX RX and TRX survey with interactive plots"><title>Optical Transceiver Survey · TX / RX / TRX</title>
<style>
:root{font-family:Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:#14263a;background:#f3f6fa;scroll-behavior:smooth}
*{box-sizing:border-box}body{margin:0} header{background:linear-gradient(125deg,#0b1d33 5%,#204f78 95%);color:#fff;padding:35px max(24px,calc((100vw - 1280px)/2)) 36px} .eyebrow{text-transform:uppercase;letter-spacing:.16em;color:#91c8ea;font-size:11px;font-weight:700}
header h1{font-size:32px;letter-spacing:-1px;margin:7px 0 11px;font-weight:750}header p{color:#d6e6f5;line-height:1.65;font-size:14px;max-width:900px;margin:0}
main{max-width:1310px;margin:24px auto;padding:0 22px}.tabs{display:flex;gap:8px;flex-wrap:wrap;margin:2px 0 17px}.tab{font-size:14px;padding:12px 19px;border-radius:9px;border:1px solid #c9d6e3;background:white;color:#284760;cursor:pointer;font-weight:700}.tab.active{background:#184e75;border-color:#184e75;color:white}
.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin-bottom:18px}.stat,.panel{background:white;border:1px solid #dce5ef;border-radius:13px;box-shadow:0 3px 15px #12263c08}.stat{padding:17px}.stat b{display:block;font-size:24px;color:#184e75}.stat small{display:block;color:#677b8f;margin-top:5px}
.panel{padding:22px;margin-bottom:19px}.panel h2{margin:0 0 6px;font-size:18px}.description{margin:0 0 17px;color:#64788b;font-size:12.5px;line-height:1.7}.controls{display:flex;flex-wrap:wrap;gap:11px;margin-bottom:14px}.control{flex:1;min-width:155px}label{display:block;font-size:11px;text-transform:uppercase;letter-spacing:.065em;color:#61788f;font-weight:700;margin-bottom:6px}select,input{width:100%;border:1px solid #d0dce9;padding:10px 11px;border-radius:8px;color:#1c3145;background:#fff;font:inherit;font-size:13px}
svg{width:100%;height:auto;max-height:440px;display:block}.legend{display:flex;align-items:center;gap:18px;flex-wrap:wrap}.key{display:inline-block;border-radius:99px;width:9px;height:9px;margin-right:5px}.muted{color:#728598;font-size:12px}.table-scroll{max-height:530px;overflow:auto}table{width:100%;min-width:1050px;border-collapse:collapse;font-size:12.5px}th{position:sticky;top:0;background:#f4f7fa;text-align:left;color:#566f84;text-transform:uppercase;font-size:10.5px;letter-spacing:.045em;z-index:1}th,td{border-bottom:1px solid #e8edf3;padding:12px 11px;vertical-align:top}tbody tr:hover{background:#f4f8fd}td.paper{max-width:370px;line-height:1.46;font-weight:600}a{color:#1567a2;text-decoration:none}a:hover{text-decoration:underline}td.paper small{font-weight:400;color:#6b7e92;display:block;margin-top:4px}.status{background:#edf4fa;border-radius:6px;padding:3px 7px;color:#47647e;font-size:11px;white-space:nowrap}.topline{display:flex;align-items:center;justify-content:space-between;gap:15px}button.export{border:1px solid #9cbad1;border-radius:8px;background:white;color:#1c5c85;padding:8px 12px;white-space:nowrap;cursor:pointer}button.export:hover{background:#eef7fc}
footer{padding:4px 0 30px;color:#64788a;font-size:12px;line-height:1.7}code{background:#eef3f7;padding:1px 4px;border-radius:3px}#empty{font-size:13px;color:#6b8497}
@media(max-width:740px){header{padding:28px 24px}header h1{font-size:25px}.stats{grid-template-columns:repeat(2,1fr)}.panel{padding:15px}.topline{align-items:start}.tab{flex:1}}
</style></head><body><header><div class="eyebrow">JSSC · Curated Literature Database</div><h1>Optical Transceiver Survey</h1>
<p>A Murmann-style, evidence-traceable performance survey for <strong>Optical RX</strong>, <strong>Optical TX</strong>, and complete <strong>Optical TRX</strong>. Each point is linked to a source. Evidence varies by record: read the review status and scope notes before comparing measurements.</p></header>
<main>__LITERATURE_SUMMARY__<nav class="tabs" aria-label="Survey category"><button class="tab active" data-view="RX">Optical RX / TIA</button><button class="tab" data-view="TX">Optical TX / Driver</button><button class="tab" data-view="TRX">Optical TRX / Links</button></nav>
<section class="stats"><div class="stat"><b id="count">–</b><small>Curated entries</small></div><div class="stat"><b id="years">–</b><small>Publication span</small></div><div class="stat"><b id="maxrate">–</b><small>Max demonstrated lane rate, Gb/s</small></div><div class="stat"><b id="dois">–</b><small>Distinct DOI records</small></div></section>
<section class="panel"><h2 id="sectiontitle">Performance Explorer</h2><p id="context" class="description"></p>
<div class="controls"><div class="control"><label for="x">X-axis</label><select id="x"></select></div><div class="control"><label for="y">Y-axis</label><select id="y"></select></div><div class="control"><label for="mod">Modulation</label><select id="mod"><option value="all">All types</option><option value="PAM4">PAM4</option><option value="NRZ">NRZ</option></select></div><div class="control"><label for="scope">Energy scope</label><select id="scope"></select></div></div>
<svg id="plot" viewBox="0 0 1050 385" role="img" aria-label="Data rate and selected performance metric scatter plot"></svg>
<div class="legend"><span id="modlegend"></span><span id="plotted" class="muted"></span><span class="muted">Hover for paper/measurement; click a point to open its source.</span></div>
</section>
<section class="panel"><div class="topline"><div><h2>Paper &amp; Implementation Database</h2><p class="description">DOI matches across TX, RX and TRX intentionally link the same publication. Empty measurements mean unreported / not verified, never zero.</p></div><button id="export" class="export">Export filtered CSV</button></div>
<div class="controls"><div class="control"><label for="search">Search titles, topologies, notes, DOI</label><input type="search" id="search" placeholder="Search MZM, MRM, VCSEL, TIA, CTLE..."></div><div class="control"><label for="yearfilter">Year</label><select id="yearfilter"></select></div></div>
<div class="table-scroll"><table><thead id="thead"></thead><tbody id="tbody"></tbody></table></div></section>
<footer>Source-of-truth files: <code>data/receiver_survey.csv</code>, <code>data/transmitter_survey.csv</code>, <code>data/transceiver_survey.csv</code>. Scope notes must be respected (e.g., laser-included TX power vs driver-only power, optical vs electrical metrics, BER thresholds, and different TX-only vs full-TRX speed). Inspired by <a href="https://github.com/bmurmann/ADC-survey" target="_blank" rel="noopener">B. Murmann's ADC Survey</a>; independent prototype, not affiliated with IEEE or Murmann.</footer></main>
<script>
const DATA=__DATA__;
const SCHEMA={
 RX:{name:'Optical RX / TIA',description:'Gain, bandwidth, IRN, sensitivity and energy are receiver-centric. Match photodiode, error metric (BER or SER), threshold, modulation and power scope.',x:[['per_lane_rate_gbps','Per-lane data rate (Gb/s)'],['year','JSSC year'],['bandwidth_ghz','RX bandwidth (GHz)'],['process_nm','Process (nm)']],y:[['energy_pj_bit','RX energy (pJ/bit)'],['bandwidth_ghz','RX bandwidth (GHz)'],['transimpedance_db_ohm','Transimpedance (dBΩ)'],['irn_ua_rms','IRN (μA rms)'],['sensitivity_dbm','Sensitivity (dBm)'],['power_mw','RX power (mW)']],columns:[['year','Year'],['paper','Paper / DOI'],['architecture','Receiver architecture'],['modulation','Mod.'],['per_lane_rate_gbps','Rate'],['bandwidth_ghz','BW'],['energy_pj_bit','Energy'],['energy_scope','Energy scope'],['review_status','Evidence']]},
 TX:{name:'Optical TX / Driver',description:'TX-specific metrics: modulator type, driver topology, optical extinction ratio, TDECQ, electrical swing and TX energy. A TX-only maximum rate may exceed the matched TRX rate.',x:[['per_lane_rate_gbps','Per-lane data rate (Gb/s)'],['year','JSSC year'],['bandwidth_ghz','TX driver bandwidth (GHz)'],['process_nm','Process (nm)']],y:[['energy_pj_bit','TX energy (pJ/bit)'],['extinction_ratio_db','Optical ER (dB)'],['tdecq_db','TDECQ (dB)'],['driver_swing_vpp','Electrical swing (Vpp)'],['jitter_ps_rms','RMS jitter (ps)'],['power_mw','TX power (mW)']],columns:[['year','Year'],['paper','Paper / DOI'],['driver_architecture','TX driver'],['modulator_type','Modulator'],['per_lane_rate_gbps','Rate'],['extinction_ratio_db','ER'],['tdecq_db','TDECQ'],['energy_pj_bit','Energy'],['energy_scope','Energy scope'],['review_status','Evidence']]},
 TRX:{name:'Optical TRX / Links',description:'System entries cover linked TX and RX under one DOI, including electrical ICs evaluated in optical links. Read power_scope for the system boundary. Link per-lane rate and energy are separate from standalone TX or RX performance.',x:[['per_lane_rate_gbps','Complete TRX lane rate (Gb/s)'],['year','JSSC year'],['process_nm','Process (nm)']],y:[['total_energy_pj_bit','Complete TRX energy (pJ/bit)'],['optical_ber','Full-link BER'],['tx_max_lane_rate_gbps','Standalone TX maximum rate (Gb/s)'],['rx_max_lane_rate_gbps','Standalone RX maximum rate (Gb/s)']],columns:[['year','Year'],['paper','Paper / DOI'],['optical_platform','Optical platform'],['tx_modulator','TX'],['rx_architecture','RX'],['per_lane_rate_gbps','TRX rate'],['tx_max_lane_rate_gbps','TX-only rate'],['total_energy_pj_bit','TRX energy'],['power_scope','Scope'],['review_status','Evidence']]}
};
const PALETTE={PAM4:'#2273b8',NRZ:'#e0a04a',BPSK:'#8257ad',FPWM:'#228967',Unspecified:'#75889a'};
let current='RX';const $=x=>document.getElementById(x);const n=v=>(v===null||v===''||v===undefined)?null:Number(v);const fmt=(v,k,r)=>{if(v===null||v===undefined||v==='')return '—';let s=String(v);if(k==='per_lane_rate_gbps'||k==='tx_max_lane_rate_gbps')return s+' Gb/s';if(k==='bandwidth_ghz')return (r.bandwidth_qualifier||'')+s+' GHz';if(k==='energy_pj_bit'||k==='total_energy_pj_bit')return s+' pJ/bit';if(k==='extinction_ratio_db')return s+' dB';if(k==='tdecq_db')return (r.tdecq_qualifier||'')+s+' dB';return s};
const svg=(tag,attrs={},content=null)=>{const e=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,v);if(content!==null)e.textContent=content;return e};
const option=(value,label)=>{let e=document.createElement('option');e.value=value;e.textContent=label;return e};
function filtered(){let q=$('search').value.toLowerCase();return DATA[current].filter(r=>($('mod').value==='all'||(r.modulation||'Unspecified')===$('mod').value)&&($('scope').value==='all'||r.energy_scope===$('scope').value)&&($('yearfilter').value==='all'||String(r.year)===$('yearfilter').value)&&Object.values(r).some(v=>String(v??'').toLowerCase().includes(q)));}
function refreshView(which){current=which;document.querySelectorAll('.tab').forEach(b=>{b.classList.toggle('active',b.dataset.view===which);b.setAttribute('aria-pressed',String(b.dataset.view===which))});let cfg=SCHEMA[which],rows=DATA[which];$('sectiontitle').textContent=cfg.name+' Performance Explorer';$('context').textContent=cfg.description+' Missing values are excluded; inequalities denote bounds, not exact point estimates.';
  for(let [key,items] of [['x',cfg.x],['y',cfg.y]]){$(key).textContent='';items.forEach(([v,l])=>$(key).append(option(v,l)));}
  $('mod').textContent='';$('mod').append(option('all','All types'));$('modlegend').textContent='';[...new Set(rows.map(r=>r.modulation||'Unspecified'))].sort().forEach(m=>{$('mod').append(option(m,m));let span=document.createElement('span'),key=document.createElement('span');key.className='key';key.style.background=PALETTE[m]||'#75889a';span.append(key,document.createTextNode(m+'  '));$('modlegend').append(span)});
  $('scope').textContent='';$('scope').append(option('all','All energy scopes'));[...new Set(rows.map(r=>r.energy_scope).filter(Boolean))].sort().forEach(s=>$('scope').append(option(s,s)));
  $('yearfilter').textContent='';$('yearfilter').append(option('all','All years'));[...new Set(rows.map(r=>r.year))].sort((a,b)=>b-a).forEach(y=>$('yearfilter').append(option(y,String(y))));$('mod').value='all';$('search').value='';
  $('count').textContent=rows.length;let ys=rows.map(r=>r.year);$('years').textContent=Math.min(...ys)+'–'+Math.max(...ys);$('maxrate').textContent=Math.max(...rows.map(r=>r.per_lane_rate_gbps||0));$('dois').textContent=new Set(rows.map(r=>r.doi)).size;
  $('thead').textContent='';let tr=document.createElement('tr');cfg.columns.forEach(([k,title])=>{let th=document.createElement('th');th.textContent=title;tr.append(th)});$('thead').append(tr);update();}
function plot(rows){let X=$('x').value,Y=$('y').value,chart=$('plot');chart.textContent='';let pts=rows.filter(r=>Number.isFinite(n(r[X]))&&Number.isFinite(n(r[Y]))).map(r=>({...r,x:n(r[X]),y:n(r[Y])}));$('plotted').textContent=`${pts.length} plotted / ${rows.length} selected`;let x0=85,x1=1015,y0=18,y1=320;
 if(!pts.length){chart.append(svg('text',{x:525,y:170,'text-anchor':'middle',fill:'#6b8195','font-size':15},'No source-verified measurements for the selected axes and filters.'));return;}
 let xmin=Math.min(...pts.map(r=>r.x)),xmax=Math.max(...pts.map(r=>r.x));let ymin=Math.min(...pts.map(r=>r.y)),ymax=Math.max(...pts.map(r=>r.y));let dx=(xmax-xmin)||Math.max(1,Math.abs(xmin)*.25),dy=(ymax-ymin)||Math.max(1,Math.abs(ymin)*.25);xmin-=dx*.13;xmax+=dx*.14;ymin-=dy*.15;ymax+=dy*.16;if(['energy_pj_bit','total_energy_pj_bit','tdecq_db','extinction_ratio_db'].includes(Y))ymin=Math.min(0,ymin);
 const px=v=>x0+(v-xmin)/(xmax-xmin)*(x1-x0),py=v=>y1-(v-ymin)/(ymax-ymin)*(y1-y0);
 for(let t=0;t<=5;t++){let yy=y1-t*(y1-y0)/5,xx=x0+t*(x1-x0)/5,a=ymin+t*(ymax-ymin)/5,b=xmin+t*(xmax-xmin)/5;chart.append(svg('line',{x1:x0,y1:yy,x2:x1,y2:yy,stroke:'#e1e8ef'}));chart.append(svg('text',{x:x0-12,y:yy+4,'text-anchor':'end','font-size':11,fill:'#63788c'},a.toPrecision(3)));chart.append(svg('text',{x:xx,y:y1+20,'text-anchor':'middle','font-size':11,fill:'#63788c'},X==='year'?b.toFixed(0):b.toPrecision(3)))}
 chart.append(svg('line',{x1:x0,y1:y1,x2:x1,y2:y1,stroke:'#9bb0c2'}));chart.append(svg('line',{x1:x0,y1:y0,x2:x0,y2:y1,stroke:'#9bb0c2'}));let xLabel=SCHEMA[current].x.find(([k])=>k===X)?.[1]||X;let yLabel=SCHEMA[current].y.find(([k])=>k===Y)?.[1]||Y;chart.append(svg('text',{x:(x0+x1)/2,y:375,'text-anchor':'middle',fill:'#395873','font-size':13},xLabel));chart.append(svg('text',{transform:'translate(19 169) rotate(-90)','text-anchor':'middle',fill:'#395873','font-size':13},yLabel));
 pts.forEach(p=>{let cx=px(p.x),cy=py(p.y),lower=(Y==='bandwidth_ghz'&&['>','>='].includes(p.bandwidth_qualifier)),upper=(Y==='tdecq_db'&&['<','<='].includes(p.tdecq_qualifier)),clr=PALETTE[p.modulation||'Unspecified']||'#75889a';let s=lower?svg('path',{d:`M${cx} ${cy-8}L${cx+8} ${cy+7}L${cx-8} ${cy+7}Z`,fill:clr,stroke:'#fff','stroke-width':2}):upper?svg('path',{d:`M${cx} ${cy+8}L${cx+8} ${cy-7}L${cx-8} ${cy-7}Z`,fill:clr,stroke:'#fff','stroke-width':2}):svg('circle',{cx,cy,r:7.5,fill:clr,stroke:'#fff','stroke-width':2});s.style.cursor='pointer';s.append(svg('title',{},`${p.id}\n${p.title}\n${xLabel}: ${p.x}\n${yLabel}: ${upper?'<':lower?'>':''}${p.y}\nScope: ${p.energy_scope||p.power_scope||'not specified'}\nSource: ${p.evidence_level}\nClick for paper`));s.addEventListener('click',()=>window.open(p.source_url,'_blank','noopener,noreferrer'));chart.append(s);});}
function table(rows){let b=$('tbody');b.textContent='';for(const r of rows){let tr=document.createElement('tr');for(const [key] of SCHEMA[current].columns){let td=document.createElement('td');if(key==='paper'){td.className='paper';let a=document.createElement('a');a.href=r.source_url;a.target='_blank';a.rel='noopener noreferrer';a.textContent=r.title;td.append(a);let sub=document.createElement('small');sub.textContent=r.doi;td.append(sub);}else if(key==='review_status'){let tag=document.createElement('span');tag.className='status';tag.textContent=r.review_status;td.append(tag);}else{td.textContent=fmt(r[key],key,r);}tr.append(td)}b.append(tr);}}
function update(){let rows=filtered();table(rows);plot(rows)}
function exportCSV(){const rows=filtered();if(!rows.length)return;let keys=Object.keys(DATA[current][0]),csv=q=>`"${String(q===undefined||q===null?'':q).replaceAll('"','""')}"`;let text=[keys.map(csv).join(','),...rows.map(r=>keys.map(k=>csv(r[k])).join(','))].join('\r\n');let url=URL.createObjectURL(new Blob(['\uFEFF',text],{type:'text/csv;charset=utf-8'}));let a=document.createElement('a');a.href=url;a.download=`optical_${current.toLowerCase()}_filtered.csv`;document.body.append(a);a.click();a.remove();URL.revokeObjectURL(url)}
document.querySelectorAll('.tab').forEach(b=>b.addEventListener('click',()=>refreshView(b.dataset.view)));['x','y','mod','scope','yearfilter'].forEach(id=>$(id).addEventListener('change',update));$('search').addEventListener('input',update);$('export').addEventListener('click',exportCSV);refreshView('RX');
</script></body></html>'''

def figures(data):
    try:
        import matplotlib
        matplotlib.use('Agg')
        matplotlib.rcParams['svg.hashsalt']='optical-transceiver-survey'
        import matplotlib.pyplot as plt
    except ImportError:
        print('matplotlib unavailable; only interactive HTML generated');return
    PLOTS.mkdir(exist_ok=True)
    for section, y, slug, ylabel in [('RX','energy_pj_bit','rx_rate_vs_energy','RX energy (pJ/bit)'),('TX','energy_pj_bit','tx_rate_vs_energy','TX energy (pJ/bit)'),('TX','extinction_ratio_db','tx_rate_vs_er','Optical extinction ratio (dB)'),('TRX','total_energy_pj_bit','trx_rate_vs_energy','Complete TRX energy (pJ/bit)')]:
        pts=[r for r in data[section] if r.get('per_lane_rate_gbps') is not None and r.get(y) is not None]
        fig,ax=plt.subplots(figsize=(9.5,5.8));palette={'PAM4':'#2273b8','NRZ':'#e0a04a','BPSK':'#8257ad','FPWM':'#228967','Unspecified':'#75889a'}
        for mod in sorted({r.get('modulation') or 'Unspecified' for r in pts}):
            group=[r for r in pts if (r.get('modulation') or 'Unspecified')==mod]
            if group: ax.scatter([r['per_lane_rate_gbps'] for r in group],[r[y] for r in group],label=mod,s=78,color=palette.get(mod,'#75889a'),alpha=.9)
        for r in pts: ax.annotate(r['id'].replace('JSSC',''),(r['per_lane_rate_gbps'],r[y]),xytext=(7,5),textcoords='offset points',fontsize=7.5)
        ax.set_xlabel('Data rate per lane (Gb/s)');ax.set_ylabel(ylabel);ax.grid(alpha=.2);ax.set_title(f'JSSC Optical {section} Survey · Preliminary records')
        if pts: ax.legend(loc='best')
        fig.text(.1,.015,f'n={len(pts)} · Incomparable energy scopes may coexist. Primary-evidence subset; human review pending.',fontsize=8,color='#555555')
        fig.tight_layout(rect=(0,.05,1,1))
        fig.canvas.draw();renderer=fig.canvas.get_renderer();occupied=[]
        for label in ax.texts:
            # Keep nearby measurements' labels distinct as the inventory grows.
            for shift in range(12):
                box=label.get_window_extent(renderer).expanded(1.02,1.15)
                if not any(box.overlaps(other) for other in occupied):break
                label.set_position((7,5+11*(shift+1)))
            occupied.append(label.get_window_extent(renderer).expanded(1.02,1.15))
        fig.savefig(PLOTS/f'{slug}.png',dpi=170)
        svg_path=PLOTS/f'{slug}.svg';fig.savefig(svg_path,metadata={'Date':None});plt.close(fig)
        svg_path.write_text('\n'.join(line.rstrip() for line in svg_path.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8')

def literature_summary():
    path=ROOT/'data'/'literature_review.csv'
    if not path.exists(): return ''
    with path.open(newline='',encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
    counts={year:{scope:sum(r['year']==str(year) and r['scope']==scope for r in rows) for scope in ('核心文献','范围待核','相关组件')} for year in sorted({int(r['year']) for r in rows},reverse=True)}
    table=''.join(f"<tr><td>{year}</td><td>{c['核心文献']}</td><td>{c['范围待核']}</td><td>{c['相关组件']}</td><td>{sum(c.values())}</td></tr>" for year,c in counts.items())
    return f'''<section class="panel"><h2>2026 → 2000 文献初筛 · {len(rows)} 篇</h2>
<p class="description">检索截止 2026-10-21。按期刊卷期年逆序；Early Access 年份暂定。文献清单包含题名线索和待核查项，以下性能图仅使用已录入的部分文献。人工检查尚未完成。</p>
<p><a href="../xls/OpticalTransceiverSurvey_待补充.xlsx">下载 Excel（含待补充分类行与人工状态栏）</a> · <a href="../data/literature_review.csv">文献清单 CSV</a> · <a href="search_protocol.md">检索方法</a></p>
<div class="table-scroll"><table style="min-width:500px"><thead><tr><th>年份</th><th>核心文献</th><th>范围待核</th><th>相关组件</th><th>合计</th></tr></thead><tbody>{table}</tbody></table></div></section>'''

def main():
    errs=check()
    if errs: raise SystemExit('Data validation failed:\n'+'\n'.join(errs))
    data=read_all();DOCS.mkdir(exist_ok=True)
    encoded=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    (DOCS/'index.html').write_text(HTML.replace('__DATA__',encoded).replace('__LITERATURE_SUMMARY__',literature_summary()),encoding='utf-8')
    figures(data)
    print('Built docs/index.html with:',', '.join(f'{k}={len(v)}' for k,v in data.items()))
if __name__=='__main__':main()
