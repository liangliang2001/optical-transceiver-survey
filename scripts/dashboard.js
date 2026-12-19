const $=id=>document.getElementById(id);
const el=(t,a={},txt)=>{const e=document.createElement(t);for(const k in a)e.setAttribute(k,a[k]);if(txt!==undefined)e.textContent=txt;return e};
const sv=(t,a={},txt)=>{const e=document.createElementNS('http://www.w3.org/2000/svg',t);for(const k in a)e.setAttribute(k,a[k]);if(txt!==undefined)e.textContent=txt;return e};
const isNum=v=>typeof v==='number'&&isFinite(v);
const fmt=v=>!isNum(v)?(v??''):Math.abs(v)>=10000?v.toLocaleString('en-US',{maximumFractionDigits:0}):Math.abs(v)>=1000?String(Math.round(v)):Math.abs(v)>=100?String(+v.toFixed(1)):String(+v.toPrecision(3));
const SUP={'-':'⁻','0':'⁰','1':'¹','2':'²','3':'³','4':'⁴','5':'⁵','6':'⁶','7':'⁷','8':'⁸','9':'⁹'};
const tickFmt=(v,log)=>{if(log&&v>0&&(v<1e-3||v>=1e5)){const e=Math.floor(Math.log10(v)+1e-9),m=+(v/10**e).toPrecision(2);
 return (m===1?'':m+'×')+'10'+String(e).replace(/./g,c=>SUP[c])}return fmt(v)};
// +1: larger is better, -1: smaller is better (used by the best-in-class frontier); other axes have no direction.
const DIR={Rate_Gbps:1,Baud_GBd:1,Agg_Gbps:1,Swing_Vppd:1,BW_GHz:1,EO_BW_GHz:1,OE_BW_GHz:1,ER_dB:1,OMA_dBm:1,Pout_dBm:1,Gain_dB:1,
 Zt_dBOhm:1,FoM_TIA:1,Imax_mApp:1,Overload_dBm:1,DR_dB:1,Gain_range_dB:1,Shoreline_Gbps_mm:1,Areal_Gbps_mm2:1,Lanes:1,WDM_ch:1,
 Link_margin_dB:1,Ch_loss_dB:1,Energy_calc_pJb:-1,Power_mW:-1,Area_mm2:-1,Sens_dBm:-1,IRN_uArms:-1,IRN_pA_rtHz:-1,THD_pct:-1,
 GDV_ps:-1,Jitter_rms_ps:-1,TDECQ_dB:-1,TX_pJb:-1,RX_pJb:-1,Tuning_pJb:-1,Laser_dBm:-1};
let zoom=null;
try{const t=localStorage.getItem('ots.theme');if(t==='dark'||t==='light')document.documentElement.dataset.theme=t}catch(e){}
const dark=()=>getComputedStyle(document.querySelector('.viz-root')).colorScheme.includes('dark');
const colors=()=>dark()?P.dark:P.light;
const css=n=>getComputedStyle(document.querySelector('.viz-root')).getPropertyValue(n).trim();
const SHEETS=['TX','RX','TRX'],SHORT={TX:'transmitters and drivers',RX:'receivers and TIAs',TRX:'links and transceivers'};
SHEETS.forEach(s=>P.rows[s].forEach(r=>{r.Type=s}));
P.rows.ALL=SHEETS.flatMap(s=>P.rows[s]);
P.groups.ALL=SHEETS;
{const seen=new Set();P.axes.ALL=[];SHEETS.forEach(s=>P.axes[s].forEach(a=>{if(!seen.has(a[0])){seen.add(a[0]);P.axes.ALL.push(a)}}))}
P.cols.ALL=['Type',...new Set(SHEETS.flatMap(s=>P.cols[s]))];
let S='ALL',sortK='Year',sortD=-1,open=new Set();
let hidden=new Set();
try{hidden=new Set(JSON.parse(localStorage.getItem('ots.hidden')||'[]'))}catch(e){}
function saveHidden(){try{localStorage.setItem('ots.hidden',JSON.stringify([...hidden]))}catch(e){}}
function rows(){return P.rows[S]}
const cgroup=r=>S==='ALL'?r.Type:r.Group;
const gkey=r=>S==='ALL'?`${r.Type} · ${r.Group}`:r.Group;
const MS={};
const groupBy=(R,key)=>{const g=new Map();for(const r of R){const k=key(r);if(!g.has(k))g.set(k,[]);g.get(k).push(r)}return g};
const papers=R=>groupBy(R,r=>r.DOI?.trim().toLowerCase()||r.ID);
const value=v=>v||'Not stated';
const isAll=id=>MS[id].sel.size===MS[id].vals.length;
function msBuild(id,label,vals,counts){
 const box=$(id);box.textContent='';box.classList.remove('open');
 const m={vals,sel:new Set(vals)};MS[id]=m;
 const btn=el('button',{type:'button',class:'msbtn','aria-haspopup':'true','aria-expanded':'false'});
 const pan=el('div',{class:'mspanel',role:'group','aria-label':label});
 const tools=el('div',{class:'mstools'}),bAll=el('button',{type:'button'},'Select all'),bNone=el('button',{type:'button'},'Clear');
 tools.append(bAll,bNone);pan.append(tools);
 const boxes=[];
 vals.forEach(v=>{const l=el('label',{class:'msopt'}),c=el('input',{type:'checkbox'});c.value=v;c.checked=true;boxes.push(c);
  const only=el('button',{type:'button',class:'only',title:`Show only ${v}`},'only');
  l.append(c,el('span',{},v),el('span',{class:'n'},String(counts[v]||0)),only);pan.append(l);
  c.addEventListener('change',()=>{c.checked?m.sel.add(v):m.sel.delete(v);sync()});
  only.addEventListener('click',e=>{e.preventDefault();e.stopPropagation();m.sel=new Set([v]);sync()})});
 function sync(quiet){boxes.forEach(c=>{c.checked=m.sel.has(c.value)});const n=m.sel.size,all=n===vals.length;
  btn.textContent=all?'All':n===0?'None':n===1?[...m.sel][0]:`${n} of ${vals.length} selected`;
  btn.classList.toggle('part',!all);btn.title=all?'':n?[...m.sel].join(', '):'Nothing selected';
  btn.setAttribute('aria-label',`${label}: ${btn.textContent}`);if(!quiet)render()}
 bAll.onclick=()=>{m.sel=new Set(vals);sync()};bNone.onclick=()=>{m.sel=new Set();sync()};
 btn.onclick=()=>{const o=!box.classList.contains('open');closeMS();if(o){box.classList.add('open');btn.setAttribute('aria-expanded','true');
  pan.style.left='0';const edge=pan.getBoundingClientRect().right;
  if(edge>window.innerWidth-16)pan.style.left=(window.innerWidth-16-edge)+'px'}};
 m.choose=values=>{m.sel=new Set(values);sync(true)};
 box.append(btn,pan);sync(true);
}
function closeMS(keep){document.querySelectorAll('.ms.open').forEach(b=>{if(b!==keep){b.classList.remove('open');b.querySelector('.msbtn').setAttribute('aria-expanded','false')}})}
const pass=(id,v)=>{const m=MS[id];return !m||m.sel.size===m.vals.length||m.sel.has(v)};
function filtered(anyYear=false){
 const y0=+$('fY0').value,y1=+$('fY1').value,q=$('fQ').value.trim().toLowerCase(),prim=$('fPrim').checked;
 return rows().filter(r=>pass('fType',r.Type)&&pass('fLink',value(r.Link_type))&&pass('fGroup',gkey(r))&&pass('fVenue',r.Venue)
  &&pass('fMod',value(r.Modulation))&&(anyYear||r.Year>=y0&&r.Year<=y1)&&(!prim||r.Primary!=='N')
  &&(!q||Object.values(r).some(v=>String(v).toLowerCase().includes(q))));
}
function opts(sel,vals,all){sel.textContent='';if(all!==undefined)sel.append(el('option',{value:''},all));vals.forEach(v=>{const o=el('option',{value:String(v)},String(v));sel.append(o)})}
function setSheet(s,reset=false){
 const oldYears=['fY0','fY1'].map(id=>$(id).value);
 const keep={};
 if(!reset)for(const id of ['fLink','fVenue','fMod'])if(MS[id]&&!isAll(id))keep[id]=[...MS[id].sel];
 S=s;open.clear();unpin();closeMS();expanded=false;
 document.querySelectorAll('.tab').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.s===s)));
 const R=rows(),cnt=f=>{const c={};R.forEach(r=>{const v=f(r);if(v)c[v]=(c[v]||0)+1});return c};
 $('fTypeWrap').hidden=s!=='ALL';
 if(s==='ALL')msBuild('fType','Type',SHEETS,cnt(r=>r.Type));else delete MS.fType;
 const mc=cnt(r=>value(r.Modulation));
 msBuild('fMod','Modulation',Object.keys(mc).sort((a,b)=>mc[b]-mc[a]),mc);
 const lc=cnt(r=>value(r.Link_type));msBuild('fLink','Link type',Object.keys(lc).sort(),lc);
 const gc=cnt(gkey),gl=s==='ALL'?SHEETS.flatMap(t=>P.groups[t].map(g=>`${t} · ${g}`)):P.groups[s];
 msBuild('fGroup','Group',gl.filter(g=>gc[g]),gc);
 const vc=cnt(r=>r.Venue);
 msBuild('fVenue','Venue',[...P.venues,...Object.keys(vc).filter(v=>!P.venues.includes(v)).sort()],vc);
 for(const id in keep){
  const m=MS[id],valid=keep[id].filter(v=>m.vals.includes(v));
  if(valid.length||!keep[id].length)m.choose(valid);
 }
 const ys=[...new Set(P.rows.ALL.map(r=>r.Year))].sort((a,b)=>a-b);
 opts($('fY0'),ys);opts($('fY1'),ys);$('fY0').value=(!reset&&oldYears[0])||ys[0];$('fY1').value=(!reset&&oldYears[1])||ys.at(-1);
 const prevX=$('ax').value,prevY=$('ay').value;
 opts($('ax'),[]);opts($('ay'),[]);
 P.axes[s].forEach(([k,l])=>{$('ax').append(el('option',{value:k},l));$('ay').append(el('option',{value:k},l))});
 $('ax').value=axisInfo(prevX)?prevX:'Rate_Gbps';$('ay').value=axisInfo(prevY)?prevY:'Energy_calc_pJb';
 if(prevX!==$('ax').value)$('lx').checked=axisInfo($('ax').value)[2];
 if(prevY!==$('ay').value)$('ly').checked=axisInfo($('ay').value)[2];
 sortK='Year';sortD=-1;render();
}
function axisInfo(k){return P.axes[S].find(a=>a[0]===k)}
function ticks(lo,hi,log,year=false){
 if(year&&!log){
  const a=Math.ceil(lo),b=Math.floor(hi),gap=Math.max(1,Math.ceil((b-a)/7));
  const t=[];for(let i=a;i<=b;i+=gap)t.push(i);return t;
 }
 if(log){const a=Math.floor(Math.log10(lo)),b=Math.ceil(Math.log10(hi));const subs=(b-a)<=3?[1,2,5]:[1];const t=[];
  for(let e=a;e<=b;e++)for(const m of subs){const v=m*10**e;if(v>=lo*0.999&&v<=hi*1.001)t.push(v)}return t}
 const span=hi-lo||1,raw=span/6,mag=10**Math.floor(Math.log10(raw)),step=[1,2,2.5,5,10].map(m=>m*mag).find(s=>s>=raw);
 const t=[];for(let v=Math.ceil(lo/step)*step;v<=hi+1e-9;v+=step)t.push(+v.toPrecision(10));return t}
function domain(vals,log,year=false){let lo=Math.min(...vals),hi=Math.max(...vals);
 if(year){const d=Math.max(.5,(hi-lo)*.03);return [lo-d,hi+d]}
 if(log){lo=lo/1.6;hi=hi*1.6}else{const p=(hi-lo)*0.08||Math.abs(hi)*0.1||1;lo-=p;hi+=p}return [lo,hi]}
let pts=[];
// The points the plot shows: plottable on these axes, not hidden, inside the zoom window.
function view(F){
 const X=$('ax').value,Y=$('ay').value,lx=$('lx').checked,ly=$('ly').checked;
 const B=F.filter(r=>isNum(r[X])&&isNum(r[Y])&&(!lx||r[X]>0)&&(!ly||r[Y]>0)),D0=B.filter(r=>!hidden.has(r.ID));
 const z=zoom&&zoom.X===X&&zoom.Y===Y&&zoom.lx===lx&&zoom.ly===ly?zoom:null;
 const D=z?D0.filter(r=>r[X]>=z.x0&&r[X]<=z.x1&&r[Y]>=z.y0&&r[Y]<=z.y1):D0;
 return {X,Y,lx,ly,ax:axisInfo(X),ay:axisInfo(Y),D,z,nh:B.length-D0.length,nz:D0.length-D.length};
}
const shapeOf=r=>r.Venue==='ISSCC'?'circle':r.Venue==='JSSC'?'square':P.journals.includes(r.Venue)?'diamond':'triangle';
function plot(F){
 const svg=$('plot');svg.textContent='';pts=[];
 const {X,Y,lx,ly,ax,ay,D,z,nh,nz}=view(F),C=colors();
 $('ptitle').textContent=`${ay[1]} vs. ${ax[1]}`;
 $('pcap').textContent=`${D.length} of ${F.length} plotted${nz?' · '+nz+' outside zoom':''}${nh?' · '+nh+' hidden':''}`;
 $('unzoom').hidden=!z;$('zoomHint').textContent=z?'Zoomed. Drag again to zoom further.':'Drag across the plot to zoom in.';
 const W=Math.min(1000,Math.max(330,svg.clientWidth||800)),H=W<550?328:Math.round(Math.max(340,W*.435));
 const m={l:W<550?55:69,r:20,t:15,b:48};
 svg.setAttribute('viewBox',`0 0 ${W} ${H}`);
 svg._map={X,Y,ax,ay,W,H};
 const energy=X==='Energy_calc_pJb'||Y==='Energy_calc_pJb';
 const reported=D.filter(r=>r.Energy_basis==='reported').length;
 const notes=[];
 if(energy&&D.length)notes.push(`Energy from ${reported} reported and ${D.length-reported} calculated values.`+(S==='ALL'?' TX and RX cover one side. TRX covers the link.':''));
 if(D.length)notes.push('Select a point for its source and measurement conditions.');
 const lg=$('legend');lg.textContent='';
 P.groups[S].forEach((g,i)=>{const n=D.filter(r=>cgroup(r)===g).length;if(!n)return;const s=el('span');const k=sv('svg',{width:12,height:12});k.append(sv('circle',{cx:6,cy:6,r:5,fill:C[i]}));s.append(k,document.createTextNode(`${S==='ALL'?`${g} · ${SHORT[g]}`:g} (${n})`));lg.append(s)});
 figUpdate();
 if(!D.length){$('plotNote').textContent='';svg.append(sv('text',{x:W/2,y:H/2,'text-anchor':'middle',fill:css('--ink2'),'font-size':13},nz?'No points inside the zoomed area.':nh?'All matching points are hidden.':!F.length?'No designs match these filters.':'No plottable values for these axes.'));return}

 const [x0,x1]=z?[z.x0,z.x1]:domain(D.map(r=>r[X]),lx,X==='Year'),[y0,y1]=z?[z.y0,z.y1]:domain(D.map(r=>r[Y]),ly,Y==='Year');
 Object.assign(svg._map,{m,x0,x1,y0,y1,lx,ly});
 const sx=v=>m.l+(lx?Math.log(v/x0)/Math.log(x1/x0):(v-x0)/(x1-x0))*(W-m.l-m.r);
 const sy=v=>H-m.b-(ly?Math.log(v/y0)/Math.log(y1/y0):(v-y0)/(y1-y0))*(H-m.t-m.b);
 const g=sv('g',{'font-size':12,fill:css('--ink2')});
 for(const t of ticks(x0,x1,lx,X==='Year')){const x=sx(t);g.append(sv('line',{x1:x,x2:x,y1:m.t,y2:H-m.b,stroke:css('--grid')}));g.append(sv('text',{x,y:H-m.b+18,'text-anchor':'middle'},X==='Year'?String(t):tickFmt(t,lx)))}
 for(const t of ticks(y0,y1,ly,Y==='Year')){const y=sy(t);g.append(sv('line',{x1:m.l,x2:W-m.r,y1:y,y2:y,stroke:css('--grid')}));g.append(sv('text',{x:m.l-8,y:y+4,'text-anchor':'end'},Y==='Year'?String(t):tickFmt(t,ly)))}
 g.append(sv('line',{x1:m.l,x2:W-m.r,y1:H-m.b,y2:H-m.b,stroke:css('--axis')}));
 g.append(sv('text',{x:(m.l+W-m.r)/2,y:H-10,'text-anchor':'middle','font-size':13},ax[1]));
 g.append(sv('text',{transform:`translate(16 ${(m.t+H-m.b)/2}) rotate(-90)`,'text-anchor':'middle','font-size':13},ay[1]));
 svg.append(g);
 if($('front').checked){
  const f=frontier(D,X,Y);
  if(f.length>1||(f.length&&X==='Year')){
   let d=`M${sx(f[0][X])},${sy(f[0][Y])}`;
   for(let i=1;i<f.length;i++)d+=`L${sx(f[i][X])},${sy(f[i-1][Y])}L${sx(f[i][X])},${sy(f[i][Y])}`;
   if(X==='Year')d+=`L${W-m.r},${sy(f.at(-1)[Y])}`;
   svg.append(sv('path',{d,fill:'none',stroke:css('--ink'),'stroke-width':1.6,'stroke-dasharray':'6 4','stroke-linejoin':'round',opacity:.8,'pointer-events':'none'}));
   const s=el('span',{title:f.map(r=>r.ID).join(', ')}),k=sv('svg',{width:20,height:12});
   k.append(sv('line',{x1:1,x2:19,y1:6,y2:6,stroke:css('--ink'),'stroke-width':1.6,'stroke-dasharray':'5 3'}));
   s.append(k,document.createTextNode(`${X==='Year'?'Record over time':'Best-in-class frontier'} (${f.length} designs)`));lg.append(s);
  }else notes.push(DIR[Y]&&(DIR[X]||X==='Year')?'Too few points for a frontier.':'The frontier needs axes where larger or smaller is clearly better (e.g. energy, rate, sensitivity, bandwidth).');
 }
 const surf=css('--surface');
 D.forEach(r=>{const gi=Math.max(0,P.groups[S].indexOf(cgroup(r))),c=C[gi],x=sx(r[X]),y=sy(r[Y]),shape=shapeOf(r);
  const a={fill:c,stroke:surf,'stroke-width':2};
  const mk=shape==='circle'?sv('circle',{cx:x,cy:y,r:5.5,...a}):shape==='square'?sv('rect',{x:x-5,y:y-5,width:10,height:10,rx:1.5,...a})
   :shape==='diamond'?sv('polygon',{points:`${x},${y-6.5} ${x+6.5},${y} ${x},${y+6.5} ${x-6.5},${y}`,...a})
   :sv('polygon',{points:`${x},${y-6.5} ${x+6},${y+4.5} ${x-6},${y+4.5}`,...a});
  svg.append(mk);pts.push({x,y,r,mk})});
 if($('labels').checked){
  if(pts.length<=80){const boxes=[],lab=sv('g',{'font-size':10.5,fill:css('--ink2'),'pointer-events':'none'});
   for(const p of pts){const w=p.r.ID.length*6+4,h=12;let x=p.x+8,y=p.y-6;if(x+w>W-m.r)x=p.x-8-w;
    const b={x,y:y-h+3,w,h};if(boxes.some(o=>b.x<o.x+o.w&&o.x<b.x+b.w&&b.y<o.y+o.h&&o.y<b.y+b.h))continue;
    boxes.push(b);lab.append(sv('text',{x,y},p.r.ID))}
   svg.append(lab);if(boxes.length<pts.length)notes.push(`${pts.length-boxes.length} overlapping labels left out.`)}
  else notes.push(`Labels appear when at most 80 points are in view (${pts.length} now). Zoom in or filter.`);
 }
 $('plotNote').textContent=notes.join(' ');
}
function frontier(D,X,Y){
 const dy=DIR[Y],dx=DIR[X];if(!dy)return [];
 const out=[];let best=-Infinity;
 if(X==='Year'){
  for(const r of [...D].sort((a,b)=>a.Year-b.Year||dy*(b[Y]-a[Y])))if(dy*r[Y]>best){best=dy*r[Y];out.push(r)}
  return out}
 if(!dx)return [];
 for(const r of [...D].sort((a,b)=>dx*(b[X]-a[X])||dy*(b[Y]-a[Y])))if(dy*r[Y]>best){best=dy*r[Y];out.push(r)}
 return out}
let drag=null,dragged=false;
function svgPt(ev){const svg=$('plot'),b=svg.getBoundingClientRect(),k=svg._map.W/b.width;return [(ev.clientX-b.left)*k,(ev.clientY-b.top)*k]}
function inPlot([x,y]){const M=$('plot')._map;return !!(M&&M.m)&&x>=M.m.l&&x<=M.W-M.m.r&&y>=M.m.t&&y<=M.H-M.m.b}
function dragStart(ev){if(ev.button!==0||ev.pointerType==='touch'||!$('plot')._map?.m)return;const p=svgPt(ev);if(inPlot(p))drag={p0:p,p1:p,id:ev.pointerId,on:false}}
function dragMove(ev){if(!drag)return false;if(!(ev.buttons&1)){drag=null;$('zrect')?.remove();return false}const M=$('plot')._map,[px,py]=svgPt(ev);
 drag.p1=[Math.min(Math.max(px,M.m.l),M.W-M.m.r),Math.min(Math.max(py,M.m.t),M.H-M.m.b)];
 const [a,b]=drag.p0,[c,d]=drag.p1;
 if(!drag.on&&Math.hypot(c-a,d-b)>5){drag.on=true;try{$('plot').setPointerCapture(drag.id)}catch(e){}unpin();$('tip').style.display='none'}
 if(drag.on){let r=$('zrect');if(!r){r=sv('rect',{id:'zrect',fill:css('--accent'),'fill-opacity':.08,stroke:css('--accent'),'stroke-dasharray':'4 3','pointer-events':'none'});$('plot').append(r)}
  r.setAttribute('x',Math.min(a,c));r.setAttribute('y',Math.min(b,d));r.setAttribute('width',Math.abs(c-a));r.setAttribute('height',Math.abs(d-b))}
 return drag.on}
function dragEnd(){if(!drag)return;const d=drag;drag=null;$('zrect')?.remove();if(!d.on)return;
 dragged=true;setTimeout(()=>{dragged=false},0);
 const [a,b]=d.p0,[c,e]=d.p1;if(Math.abs(c-a)<8||Math.abs(e-b)<8)return;
 const M=$('plot')._map,fx=(Math.min(a,c)-M.m.l)/(M.W-M.m.l-M.m.r),gx=(Math.max(a,c)-M.m.l)/(M.W-M.m.l-M.m.r);
 const fy=(M.H-M.m.b-Math.max(b,e))/(M.H-M.m.t-M.m.b),gy=(M.H-M.m.b-Math.min(b,e))/(M.H-M.m.t-M.m.b);
 const ix=t=>M.lx?M.x0*(M.x1/M.x0)**t:M.x0+t*(M.x1-M.x0),iy=t=>M.ly?M.y0*(M.y1/M.y0)**t:M.y0+t*(M.y1-M.y0);
 zoom={X:M.X,Y:M.Y,lx:M.lx,ly:M.ly,x0:ix(fx),x1:ix(gx),y0:iy(fy),y1:iy(gy)};render()}
function nearest(ev){const svg=$('plot'),b=svg.getBoundingClientRect(),k=svg._map.W/b.width;const px=(ev.clientX-b.left)*k,py=(ev.clientY-b.top)*k;
 let best=null,bd=15*k;for(const p of pts){const d=Math.hypot(p.x-px,p.y-py);if(d<bd){bd=d;best=p}}return best}
let hot=null,pin=null;
function hover(ev){if(dragMove(ev)||pin||!$('plot')._map?.m)return;const p=nearest(ev),tip=$('tip');
 if(!p){tip.style.display='none';hot=null;$('plot').style.cursor=inPlot(svgPt(ev))?'crosshair':'default';return}
 hot=p;$('plot').style.cursor='pointer';showTip(p,false)}
function showTip(p,pinned){const tip=$('tip');
 const {X,Y,ax,ay}=$('plot')._map,r=p.r;tip.textContent='';
 const show=(k,v)=>k==='Year'?String(v):fmt(v);
 tip.append(el('b',{},`${ay[1]}  ·  ${show(Y,r[Y])}`),el('div',{},`${ax[1]}  ·  ${show(X,r[X])}`));
 tip.append(el('div',{style:'margin-top:4px;font-weight:600'},`${r.ID}`));
 tip.append(el('div',{},r.Title||''));
 for(const k of [...(S==='ALL'?['Type']:[]),'Group','Modulation','Power_scope','Energy_basis'])if(r[k])tip.append(el('div',{class:'k'},`${k.replace('_',' ')}: ${r[k]}`));
 if(r.Primary==='N')tip.append(el('div',{class:'k'},`journal/conference twin of ${r.Duplicate_of}`));
 if(pinned){const bar=el('div',{class:'tipact'});
  const h=el('button',{type:'button',class:'btn'},'Hide this point');h.onclick=()=>{hidden.add(r.ID);saveHidden();render()};bar.append(h);
  if(r.DOI)bar.append(el('a',{class:'btn',href:'https://doi.org/'+r.DOI,target:'_blank',rel:'noopener'},'Open paper'));
  const t=el('button',{type:'button',class:'btn'},'Show in table');t.onclick=()=>showInTable(r.ID);bar.append(t);
  const x=el('button',{type:'button',class:'x','aria-label':'Close'},'×');x.onclick=unpin;bar.append(x);tip.append(bar)}
 tip.classList.toggle('pinned',pinned);
 const box=$('plot').getBoundingClientRect(),k=box.width/$('plot')._map.W;tip.style.display='block';
 let lx=p.x*k+14,ly=p.y*k+14;if(lx+330>box.width)lx=p.x*k-14-Math.min(330,tip.offsetWidth);if(ly+tip.offsetHeight>box.height)ly=p.y*k-14-tip.offsetHeight;
 tip.style.left=Math.max(0,Math.min(lx,box.width-tip.offsetWidth))+'px';tip.style.top=($('plot').offsetTop+Math.max(0,ly))+'px';}
function click(ev){if(dragged||!$('plot')._map?.m)return;const p=nearest(ev);unpin();if(!p)return;pin=p;
 $('plot').append(sv('circle',{id:'pinring',cx:p.x,cy:p.y,r:11,fill:'none',stroke:css('--ink'),'stroke-width':1.5,'pointer-events':'none'}));
 showTip(p,true);$('tip').querySelector('.tipact .btn')?.focus({preventScroll:true})}
function unpin(){pin=null;$('pinring')?.remove();const t=$('tip');t.style.display='none';t.classList.remove('pinned')}
function showInTable(id){open.add(id);unpin();const F=filtered();table(F);
 const row=[...document.querySelectorAll('#tbody tr.row')].find(tr=>tr.dataset.id===id);if(row){row.scrollIntoView({block:'center',behavior:'smooth'});row.querySelector('button.lnk')?.focus({preventScroll:true})}}
function hidbar(){const b=$('hidbar');b.textContent='';const H=rows().filter(r=>hidden.has(r.ID));b.hidden=!H.length;if(!H.length)return;
 b.append(el('span',{},`Hidden from the plot (${H.length}, remembered in this browser):`));
 H.forEach(r=>{const c=el('button',{type:'button',class:'chip',title:`Show ${r.ID} in the plot again`},`${r.ID} ×`);c.onclick=()=>{hidden.delete(r.ID);saveHidden();render()};b.append(c)});
 const a=el('button',{type:'button',class:'lnk'},'Show all');a.onclick=()=>{H.forEach(r=>hidden.delete(r.ID));saveHidden();render()};b.append(a)}
// One card: the design-point count and a column per year, stacked TX / RX / TRX in the series colours
// (one colour on a single-type tab). The columns use every filter except the year range (years outside
// it are dimmed); select a year to show only that year, select it again to clear.
function stats(F){
 const box=$('stats');box.replaceChildren();
 const FA=filtered(true),y0=+$('fY0').value,y1=+$('fY1').value,ys=F.map(r=>r.Year),C=colors();
 const types=S==='ALL'?SHEETS:[S],col=t=>S==='ALL'?C[SHEETS.indexOf(t)]:css('--accent');
 const all=P.rows.ALL.map(r=>r.Year),a=Math.min(...all),b=Math.max(...all),by=new Map();
 for(const r of FA){if(!by.has(r.Year))by.set(r.Year,[]);by.get(r.Year).push(r)}
 const counts=[];for(let y=a;y<=b;y++)counts.push([y,by.get(y)||[]]);
 const mx=Math.max(1,...counts.map(c=>c[1].length)),peak=counts.reduce((p,c)=>c[1].length>p[1].length?c:p,counts[0]);
 const card=el('div',{class:'stat trend'}),info=el('div',{class:'tinfo'});
 const v=el('div',{class:'v'},String(F.length)),pl=n=>n+' paper'+(n===1?'':'s');
 const lo=Math.min(...ys),hi=Math.max(...ys),note=ys.length?`${pl(papers(F).size)} · ${lo===hi?lo:lo+'–'+hi}`:'No results';
 const key=el('div',{class:'tkey'});
 if(S==='ALL')SHEETS.forEach(t=>key.append(el('span',{class:'sw',style:`--c:${col(t)}`},`${t} ${F.filter(r=>r.Type===t).length}`)));
 const read=el('div',{class:'read'}),idle=y0===a&&y1===b?'Per year. Select a year to filter.':`${y0===y1?y0:y0+'–'+y1} selected. Select it again to clear.`;
 read.textContent=idle;
 info.append(el('div',{class:'l'},'Design points'),v,el('div',{class:'d'},note));if(S==='ALL')info.append(key);info.append(read);
 const chart=el('div',{class:'yrs',role:'group','aria-label':'Design points per year'+(S==='ALL'?', by type':'')});
 for(const [y,R] of counts){
  const n=R.length,per=types.map(t=>R.filter(r=>r.Type===t).length);
  const tip=`${y}: ${n} design point${n===1?'':'s'}${S==='ALL'&&n?' ('+types.map((t,i)=>`${t} ${per[i]}`).join(' · ')+')':''}`;
  const out=y<y0||y>y1,on=y0===y1&&y===y0;
  const bt=el('button',{type:'button',class:'yb'+(out?' out':'')+(y%10===0?' y10':y%5===0?' y5':''),'aria-label':tip,'aria-pressed':String(on),title:tip});
  if(!n)bt.disabled=true;
  const w=el('span',{class:'bw'}),stack=el('span',{class:'stack',style:`height:${(86*n/mx).toFixed(1)}%`});
  types.forEach((t,i)=>{if(per[i])stack.append(el('i',{style:`flex-grow:${per[i]};background:${col(t)}`}))});
  if(y===peak[0]&&n)w.append(el('b',{},String(n)));
  w.append(stack);bt.append(w,el('span',{class:'yl'},String(y)));
  bt.onmouseenter=bt.onfocus=()=>{read.textContent=tip};bt.onmouseleave=bt.onblur=()=>{read.textContent=idle};
  bt.onclick=()=>{$('fY0').value=String(on?a:y);$('fY1').value=String(on?b:y);render()};
  chart.append(bt)}
 card.append(info,chart);box.append(card);
}
let expanded=false;
function pickVenue(v){MS.fVenue.choose(v===undefined?MS.fVenue.vals:[v]);expanded=false;render()}
// Venue statistics: one bar per venue, split by type (TX/RX/TRX in the series colours) on the All tab.
function venues(F){
 const box=$('bars'),C=colors(),split=S==='ALL',limit=10;
 const groups=[...groupBy(F,r=>r.Venue)].map(([k,R])=>{const ys=R.map(r=>r.Year);
  return {k,total:R.length,papers:papers(R).size,by:SHEETS.map(s=>R.filter(r=>r.Type===s).length),y0:Math.min(...ys),y1:Math.max(...ys)}})
  .sort((a,b)=>b.total-a.total||a.k.localeCompare(b.k));
 const max=Math.max(1,...groups.map(g=>g.total)),active=!isAll('fVenue'),single=MS.fVenue.sel.size===1;
 const key=$('venueKey'),lab=el('span',{class:'lab'});
 if(split)SHEETS.forEach((s,i)=>lab.append(el('span',{class:'sw',style:`--c:${C[i]}`},s)));
 else lab.append(el('span',{class:'sw',style:'--c:var(--ftbar)'},'Design points'));
 key.replaceChildren(lab,el('span',{},'Points'),el('span',{},'Papers'));
 box.replaceChildren();
 for(const g of groups.slice(0,expanded?groups.length:limit)){
  const yrs=g.y0===g.y1?String(g.y0):`${g.y0}–${g.y1}`;
  const parts=split?' ('+SHEETS.map((s,i)=>`${s} ${g.by[i]}`).join(', ')+')':'';
  const label=`${g.k}: ${g.total} design points${parts}, ${g.papers} papers, ${yrs}`;
  const on=active&&single&&MS.fVenue.sel.has(g.k);
  const row=el('button',{class:'barrow',title:label,'aria-label':label,'aria-pressed':String(on)});
  const track=el('span',{class:'track','aria-hidden':'true'});
  if(split)g.by.forEach((n,i)=>{if(n)track.append(el('i',{style:`width:${100*n/max}%;background:${C[i]}`}))});
  else track.append(el('i',{style:`width:${100*g.total/max}%`}));
  const name=el('span',{class:'vn'},g.k);name.append(el('small',{},yrs));
  row.append(name,track,el('b',{},g.total),el('span',{},g.papers));
  row.onclick=()=>pickVenue(on?undefined:g.k);
  box.append(row);
 }
 if(!groups.length)box.append(el('p',{class:'cap'},'No matching records.'));
 $('more').hidden=groups.length<=limit;
 $('more').textContent=expanded?'Show fewer':`Show all ${groups.length} venues`;
 $('clearGroup').hidden=!active;
 const J=groups.filter(g=>P.journals.includes(g.k)),Cf=groups.filter(g=>!P.journals.includes(g.k));
 const sum=G=>G.reduce((a,g)=>a+g.total,0),pl=(n,w)=>n+' '+w+(n===1?'':'s');
 $('venueSum').textContent=groups.length?`${pl(J.length,'journal')} with ${pl(sum(J),'design point')}; ${pl(Cf.length,'conference')} with ${pl(sum(Cf),'design point')}.`:'';
}
function table(F){
 const cols=P.table[S];
 const labels={Rate_Gbps:'Lane (Gb/s)',Energy_calc_pJb:'Energy (pJ/b)',Agg_Gbps:'Total (Gb/s)',Swing_Vppd:'Swing (Vppd)',IRN_uArms:'IRN (µArms)',Zt_dBOhm:'Zt (dBΩ)',BW_GHz:'BW (GHz)',Sens_dBm:'Sensitivity (dBm)'};
 const th=$('thead'),tb=$('tbody');th.textContent='';tb.textContent='';
 const tr=el('tr');cols.forEach(k=>{const h=el('th',{scope:'col','aria-sort':sortK===k?(sortD>0?'ascending':'descending'):'none'});const control=el('button',{},labels[k]||k.replaceAll('_',' '));h.append(control);control.onclick=()=>{sortD=sortK===k?-sortD:(isNum(F.find(r=>r[k]!==undefined)?.[k])?-1:1);sortK=k;render()};tr.append(h)});th.append(tr);
 const R=[...F].sort((a,b)=>{const x=a[sortK],y=b[sortK];if(x===undefined&&y===undefined)return 0;if(x===undefined)return 1;if(y===undefined)return -1;return (isNum(x)&&isNum(y)?x-y:String(x).localeCompare(String(y)))*sortD});
 for(const r of R){const hid=hidden.has(r.ID),row=el('tr',{class:hid?'row hid':'row','data-id':r.ID});
  for(const k of cols){const v=r[k];const td=el('td',{class:isNum(v)?'n':k==='Title'?'t':''});
   if(k==='ID'){const b=el('button',{class:'lnk','aria-expanded':String(open.has(r.ID))},r.ID);b.onclick=()=>{open.has(r.ID)?open.delete(r.ID):open.add(r.ID);table(F)};td.append(b);if(hid)td.append(el('span',{class:'hidtag'},'hidden'))}
   else if(k==='Title'&&r.DOI){td.append(el('a',{href:'https://doi.org/'+r.DOI,target:'_blank',rel:'noopener'},v||r.DOI))}
   else td.textContent=k==='Year'?v:fmt(v);
   row.append(td)}
  tb.append(row);
  if(open.has(r.ID)){const d=el('tr',{class:'det'}),td=el('td',{colspan:cols.length}),dl=el('dl');
   for(const k of new Set(['Type','DOI','Source','Notes','Power_scope','Energy_basis',...P.cols[r.Type]])){
    if(r[k]===undefined||r[k]===''||k==='Evidence')continue;
    const dd=el('dd'),url=k==='DOI'?'https://doi.org/'+r[k]:k==='Source'&&/^https?:\/\/\S+$/i.test(r[k])?r[k]:null;
    if(url)dd.append(el('a',{href:url,target:'_blank',rel:'noopener'},r[k]));
    else dd.textContent=String(r[k])+(P.units[k]&&isNum(r[k])?' '+P.units[k]:'');
    dl.append(el('dt',{},k),dd);
   }
   const hb=el('button',{type:'button',class:'btn'},hid?'Show in plot again':'Hide in plot');hb.onclick=()=>{hid?hidden.delete(r.ID):hidden.add(r.ID);saveHidden();render()};
   const details=el('div',{class:'detail'});details.append(dl,hb);td.append(details);d.className='det';d.append(td);tb.append(d)}}
}
function exportCSV(){
 const F=filtered();
 const records=F,cols=P.cols[S];
 if(!records.length)return;
 const q=v=>'"'+String(v??'').replaceAll('"','""')+'"';
 const txt=[cols.join(','),...records.map(r=>cols.map(k=>q(r[k])).join(','))].join('\r\n');
 download('\uFEFF'+txt,`optical_${S.toLowerCase()}_filtered.csv`,'text/csv;charset=utf-8');
}
function download(data,name,type){
 const href=URL.createObjectURL(new Blob([data],{type})),a=el('a',{href,download:name});
 document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(href),1500);
}
// ---------- Figure export in IEEE style: PDF, SVG and 600 dpi PNG of the current view ----------
// Units are points (1/72 in). Single column 3.5 in, double column 7.16 in; Times, 8 pt text, 9 pt axis titles.
// Times-Roman advance widths for ASCII 32-126 (Adobe AFM, 1/1000 em); Times New Roman uses the same widths.
const TIMES=[250,333,408,500,500,833,778,180,333,333,500,564,250,333,250,278,...Array(10).fill(500),278,278,564,564,564,444,921,
 722,667,667,722,611,556,722,722,333,389,722,611,889,722,722,556,722,667,556,611,722,722,944,722,722,611,333,278,333,469,500,333,
 444,500,444,500,444,333,500,500,278,278,500,278,778,500,500,500,500,333,389,278,500,500,722,500,500,444,480,200,480,541];
const WINANSI={'µ':[0xB5,500],'²':[0xB2,300],'³':[0xB3,300],'×':[0xD7,564],'·':[0xB7,250],'°':[0xB0,400],'±':[0xB1,564],'–':[0x96,500],'—':[0x97,1000]};
const SYMBOL={'Ω':[0x57,768],'√':[0xD6,549],'−':[0x2D,549],'μ':[0x6D,576],'λ':[0x6C,549],'Δ':[0x44,612],'≈':[0xBB,549],'≤':[0xA3,549],'≥':[0xB3,549]};
// [PDF font (1 Times-Roman, 2 Symbol), byte code, width]
function glyph(ch){const c=ch.charCodeAt(0);if(c>=32&&c<=126)return [1,c,TIMES[c-32]];if(WINANSI[ch])return [1,...WINANSI[ch]];if(SYMBOL[ch])return [2,...SYMBOL[ch]];return [1,63,444]}
// Label markup: 10^{−6} sets the exponent as a superscript.
function runs(s){const out=[],re=/\^\{([^}]*)\}/g;let i=0,m;while((m=re.exec(s))){if(m.index>i)out.push({t:s.slice(i,m.index)});out.push({t:m[1],sup:true});i=re.lastIndex}if(i<s.length)out.push({t:s.slice(i)});return out}
const SUPK=.7,RISE=.36,minus=s=>String(s).replace(/^-/,'−');
function textW(s,size){let w=0;for(const r of runs(s))for(const ch of r.t)w+=glyph(ch)[2]*(r.sup?SUPK:1);return w*size/1000}
function figTicks(lo,hi,log,year){
 const major=[],minor=[],near=v=>v>=lo*(1-1e-9)&&v<=hi*(1+1e-9);
 if(log){
  const a=Math.floor(Math.log10(lo)),b=Math.ceil(Math.log10(hi)),dec=[];
  for(let e=a;e<=b;e++)if(near(10**e))dec.push(e);
  if(dec.length>=2){
   const plain=dec.every(e=>e>=-2&&e<=3),step=Math.ceil(dec.length/7);
   dec.forEach((e,i)=>major.push({v:10**e,label:i%step?'':plain?fmt(10**e):`10^{${minus(e)}}`}));
   if(b-a<=7)for(let e=a;e<=b;e++)for(let m=2;m<=9;m++){const v=m*10**e;if(v>lo&&v<hi)minor.push(v)}
  }else for(let e=a;e<=b;e++)for(let m=1;m<=9;m++){const v=m*10**e;if(!near(v))continue;
   if([1,2,5].includes(m))major.push({v,label:fmt(v)});else minor.push(v)}
  return {major,minor};
 }
 for(const v of ticks(lo,hi,false,year))major.push({v,label:year?String(v):minus(fmt(v))});
 return {major,minor};
}
// Log axes spanning 1.5+ decades end on whole decades; linear axes end on a tick.
function figDomain(vals,log,year){
 if(year)return domain(vals,false,true);
 let lo=Math.min(...vals),hi=Math.max(...vals);
 if(log){const a=Math.log10(lo/1.3),b=Math.log10(hi*1.3);return b-a>=1.5?[10**Math.floor(a),10**Math.ceil(b)]:[lo/1.3,hi*1.3]}
 const p=(hi-lo)*.06||Math.abs(hi)*.1||1;lo-=p;hi+=p;
 const t=ticks(lo,hi,false),st=t.length>1?t[1]-t[0]:1,r=v=>+v.toPrecision(12);
 return [r(Math.floor(lo/st+1e-9)*st),r(Math.ceil(hi/st-1e-9)*st)];
}
const FIG={1:{W:252,ratio:.72,mk:2.3},2:{W:516,ratio:.36,mk:2.5}};
const TYPE_NAME={TX:'Transmitters (TX)',RX:'Receivers (RX)',TRX:'Transceivers (TRX)'};
function figModel(cols){
 const V=view(filtered());if(!V.D.length)return null;
 const {X,Y,lx,ly,ax,ay,D,z}=V,cfg=FIG[cols],W=cfg.W,FS=8,LS=9,C=P.light,mr=cfg.mk,items=[];
 const [x0,x1]=z?[z.x0,z.x1]:figDomain(D.map(r=>r[X]),lx,X==='Year');
 const [y0,y1]=z?[z.y0,z.y1]:figDomain(D.map(r=>r[Y]),ly,Y==='Year');
 const xt=figTicks(x0,x1,lx,X==='Year'),yt=figTicks(y0,y1,ly,Y==='Year');
 // Legend: colour groups on the first line; marker shapes and the frontier on the next.
 const grey='#4d4d4d',SHN={circle:'ISSCC',square:'JSSC',triangle:'Other conference',diamond:'Other journal'};
 const row1=P.groups[S].map((g,i)=>({g,i})).filter(({g})=>D.some(r=>cgroup(r)===g))
  .map(({g,i})=>({sw:{shape:'circle',f:C[i]},label:S==='ALL'?TYPE_NAME[g]:g}));
 const row2=['circle','square','triangle','diamond'].filter(s=>D.some(r=>shapeOf(r)===s)).map(s=>({sw:{shape:s,f:grey},label:SHN[s]}));
 const fr=$('front').checked?frontier(D,X,Y):[],showF=fr.length>1||(fr.length>0&&X==='Year');
 if(showF)row2.push({sw:{line:true},label:X==='Year'?'Record over time':'Best-in-class frontier'});
 const lines=[];
 for(const row of [row1,row2]){let cur=[],w=0;
  for(const e of row){e.w=11+textW(e.label,FS);if(cur.length&&w+10+e.w>W-6){lines.push({es:cur,w});cur=[];w=0}w+=(cur.length?10:0)+e.w;cur.push(e)}
  if(cur.length)lines.push({es:cur,w})}
 const LH=11,legH=lines.length*LH,ylw=Math.max(0,...yt.major.map(t=>textW(t.label,FS)));
 const lastX=xt.major.filter(t=>t.label).at(-1),xr=lastX?textW(lastX.label,FS)/2:0;
 const L=2+LS+4+ylw+3,R=Math.max(6,xr+2),T=legH?legH+8:6,bw=W-L-R,bh=Math.round(bw*cfg.ratio),H=T+bh+4+FS+4+LS+4;
 const sx=v=>L+(lx?Math.log(v/x0)/Math.log(x1/x0):(v-x0)/(x1-x0))*bw;
 const sy=v=>T+bh-(ly?Math.log(v/y0)/Math.log(y1/y0):(v-y0)/(y1-y0))*bh;
 const line=(x1,y1,x2,y2,s,w,dash)=>items.push({k:'line',x1,y1,x2,y2,s,w,dash});
 const text=(x,y,t,size,anchor,rot,f)=>items.push({k:'text',x,y,t,size,anchor,rot,f});
 const mark=(shape,x,y,st)=>{const r=mr;
  if(shape==='circle')return items.push({k:'circle',x,y,r,...st});
  const q=r*.88,d=r*1.25,pts=shape==='square'?[[x-q,y-q],[x+q,y-q],[x+q,y+q],[x-q,y+q]]
   :shape==='diamond'?[[x,y-d],[x+d,y],[x,y+d],[x-d,y]]:[[x,y-r*1.3],[x+r*1.13,y+r*.65],[x-r*1.13,y+r*.65]];
  items.push({k:'path',pts,close:true,...st})};
 for(const t of xt.major){const x=sx(t.v);if(x>L+.5&&x<L+bw-.5)line(x,T,x,T+bh,'#c8c8c8',.3,[1,1.5])}
 for(const t of yt.major){const y=sy(t.v);if(y>T+.5&&y<T+bh-.5)line(L,y,L+bw,y,'#c8c8c8',.3,[1,1.5])}
 // Filled markers; a thin white edge separates overlaps.
 const placed=[];
 for(const r of D){
  const c=C[Math.max(0,P.groups[S].indexOf(cgroup(r)))],x=sx(r[X]),y=sy(r[Y]);
  mark(shapeOf(r),x,y,{f:c,s:'#ffffff',w:.3});placed.push({r,x,y})}
 if(showF){const p=[[sx(fr[0][X]),sy(fr[0][Y])]];
  for(let i=1;i<fr.length;i++)p.push([sx(fr[i][X]),sy(fr[i-1][Y])],[sx(fr[i][X]),sy(fr[i][Y])]);
  if(X==='Year')p.push([L+bw,sy(fr.at(-1)[Y])]);
  items.push({k:'path',pts:p,s:'#000000',w:.7,dash:[3,2]})}
 if($('labels').checked&&placed.length<=60){const boxes=[],fs=5.5;
  for(const p of placed){const w=textW(p.r.ID,fs);let x=p.x+mr+1.5;if(x+w>L+bw)x=p.x-mr-1.5-w;
   const b={x,y:p.y-1-fs*.75,w,h:fs};if(boxes.some(o=>b.x<o.x+o.w&&o.x<b.x+b.w&&b.y<o.y+o.h&&o.y<b.y+b.h))continue;
   boxes.push(b);text(x,p.y-1,p.r.ID,fs,'start',0,'#333333')}}
 // Boxed axes with inward ticks on all four sides.
 items.push({k:'rect',x:L,y:T,rw:bw,rh:bh,s:'#000000',w:.6});
 for(const t of xt.major){const x=sx(t.v);line(x,T+bh,x,T+bh-3,'#000000',.5);line(x,T,x,T+3,'#000000',.5);if(t.label)text(x,T+bh+4+FS*.8,t.label,FS,'middle')}
 for(const v of xt.minor){const x=sx(v);line(x,T+bh,x,T+bh-1.6,'#000000',.4);line(x,T,x,T+1.6,'#000000',.4)}
 for(const t of yt.major){const y=sy(t.v);line(L,y,L+3,y,'#000000',.5);line(L+bw,y,L+bw-3,y,'#000000',.5);if(t.label)text(L-3,y+FS*.33,t.label,FS,'end')}
 for(const v of yt.minor){const y=sy(v);line(L,y,L+1.6,y,'#000000',.4);line(L+bw,y,L+bw-1.6,y,'#000000',.4)}
 text(L+bw/2,T+bh+4+FS+4+LS*.75,ax[1],LS,'middle');
 text(2+LS*.75,T+bh/2,ay[1],LS,'middle',-90);
 lines.forEach((l,i)=>{let x=Math.max(2,Math.min(L+bw/2-l.w/2,W-2-l.w));const y=4+i*LH+LH/2;
  for(const e of l.es){
   if(e.sw.line)line(x,y,x+9,y,'#000000',.7,[3,2]);
   else mark(e.sw.shape,x+4,y,{f:e.sw.f,s:'#ffffff',w:.3});
   text(x+11,y+FS*.33,e.label,FS,'start');x+=e.w+10}});
 return {W,H,items,title:`${ay[1]} vs. ${ax[1]}`};
}
const n2=v=>String(+(+v).toFixed(2));
function figSVG(M){
 const e=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
 const st=it=>`fill="${it.f||'none'}"`+(it.s?` stroke="${it.s}" stroke-width="${n2(it.w)}"`:'')+(it.dash?` stroke-dasharray="${it.dash.join(' ')}"`:'');
 let o=`<svg xmlns="http://www.w3.org/2000/svg" width="${n2(M.W)}pt" height="${n2(M.H)}pt" viewBox="0 0 ${n2(M.W)} ${n2(M.H)}" font-family="'Times New Roman', Times, serif"><title>${e(M.title)}</title><rect width="100%" height="100%" fill="#ffffff"/>`;
 for(const it of M.items){
  if(it.k==='line')o+=`<line x1="${n2(it.x1)}" y1="${n2(it.y1)}" x2="${n2(it.x2)}" y2="${n2(it.y2)}" ${st(it)}/>`;
  else if(it.k==='path')o+=`<path d="M${it.pts.map(p=>n2(p[0])+' '+n2(p[1])).join('L')}${it.close?'Z':''}" ${st(it)} stroke-linejoin="round"/>`;
  else if(it.k==='circle')o+=`<circle cx="${n2(it.x)}" cy="${n2(it.y)}" r="${n2(it.r)}" ${st(it)}/>`;
  else if(it.k==='rect')o+=`<rect x="${n2(it.x)}" y="${n2(it.y)}" width="${n2(it.rw)}" height="${n2(it.rh)}" ${st(it)}/>`;
  else{let inner='',up=false;
   for(const r of runs(it.t)){if(r.sup){inner+=`<tspan dy="${n2(-it.size*RISE)}" font-size="${n2(it.size*SUPK)}">${e(r.t)}</tspan>`;up=true}
    else{inner+=up?`<tspan dy="${n2(it.size*RISE)}">${e(r.t)}</tspan>`:e(r.t);up=false}}
   o+=`<text x="${n2(it.x)}" y="${n2(it.y)}" font-size="${n2(it.size)}" text-anchor="${it.anchor||'start'}" fill="${it.f||'#000000'}"${it.rot?` transform="rotate(${it.rot} ${n2(it.x)} ${n2(it.y)})"`:''}>${inner}</text>`}
 }
 return o+'</svg>';
}
// Minimal PDF 1.4 writer: one page, vector paths, text in the standard Times-Roman and Symbol fonts.
function figPDF(M){
 const Yp=y=>M.H-y,rgb=h=>{const v=parseInt(h.slice(1),16);return [v>>16&255,v>>8&255,v&255].map(x=>n2(x/255)).join(' ')};
 const style=it=>(it.f?rgb(it.f)+' rg ':'')+(it.s?rgb(it.s)+' RG '+n2(it.w)+' w ':'')+(it.dash?`[${it.dash.join(' ')}] 0 d `:'[] 0 d ');
 const paint=it=>it.f&&it.s?'B':it.f?'f':'S',ops=['1 j'];
 for(const it of M.items){
  if(it.k==='line')ops.push(style(it)+`${n2(it.x1)} ${n2(Yp(it.y1))} m ${n2(it.x2)} ${n2(Yp(it.y2))} l S`);
  else if(it.k==='path')ops.push(style(it)+it.pts.map((p,i)=>`${n2(p[0])} ${n2(Yp(p[1]))} ${i?'l':'m'}`).join(' ')+(it.close?' h ':' ')+paint(it));
  else if(it.k==='rect')ops.push(style(it)+`${n2(it.x)} ${n2(Yp(it.y+it.rh))} ${n2(it.rw)} ${n2(it.rh)} re `+paint(it));
  else if(it.k==='circle'){const x=it.x,y=Yp(it.y),r=it.r,k=.5523*r,c=(...a)=>a.map(n2).join(' ');
   ops.push(style(it)+`${c(x+r,y)} m ${c(x+r,y+k,x+k,y+r,x,y+r)} c ${c(x-k,y+r,x-r,y+k,x-r,y)} c ${c(x-r,y-k,x-k,y-r,x,y-r)} c ${c(x+k,y-r,x+r,y-k,x+r,y)} c h `+paint(it))}
  else{const w=textW(it.t,it.size),off=it.anchor==='middle'?w/2:it.anchor==='end'?w:0;
   let s=`BT ${rgb(it.f||'#000000')} rg `+(it.rot===-90?`0 1 -1 0 ${n2(it.x)} ${n2(Yp(it.y)-off)} Tm `:`1 0 0 1 ${n2(it.x-off)} ${n2(Yp(it.y))} Tm `);
   for(const r of runs(it.t)){const size=it.size*(r.sup?SUPK:1);let font=0,hex='';
    const flush=()=>{if(hex)s+=`/F${font} ${n2(size)} Tf <${hex}> Tj `;hex=''};
    s+=`${r.sup?n2(it.size*RISE):0} Ts `;
    for(const ch of r.t){const [f,code]=glyph(ch);if(f!==font){flush();font=f}hex+=code.toString(16).padStart(2,'0')}
    flush()}
   ops.push(s+'ET')}
 }
 const stream=ops.join('\n'),d=new Date(),pad=v=>String(v).padStart(2,'0');
 const date=`D:${d.getFullYear()}${pad(d.getMonth()+1)}${pad(d.getDate())}${pad(d.getHours())}${pad(d.getMinutes())}${pad(d.getSeconds())}`;
 const str=s=>String(s).replace(/[^\x20-\x7e]/g,'').replace(/[()\\]/g,'\\$&');
 const objs=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
  `<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${n2(M.W)} ${n2(M.H)}] /Resources << /Font << /F1 5 0 R /F2 6 0 R >> /ProcSet [/PDF /Text] >> /Contents 4 0 R >>`,
  `<< /Length ${stream.length} >>\nstream\n${stream}\nendstream`,
  '<< /Type /Font /Subtype /Type1 /BaseFont /Times-Roman /Encoding /WinAnsiEncoding >>','<< /Type /Font /Subtype /Type1 /BaseFont /Symbol >>',
  `<< /Title (${str(M.title)}) /Creator (Optical Transceiver Survey dashboard) /CreationDate (${date}) >>`];
 let out='%PDF-1.4\n';const off=[];
 objs.forEach((o,i)=>{off.push(out.length);out+=`${i+1} 0 obj\n${o}\nendobj\n`});
 const xref=out.length;
 out+=`xref\n0 ${objs.length+1}\n0000000000 65535 f \n`+off.map(o=>String(o).padStart(10,'0')+' 00000 n \n').join('');
 return out+`trailer\n<< /Size ${objs.length+1} /Root 1 0 R /Info ${objs.length} 0 R >>\nstartxref\n${xref}\n%%EOF\n`;
}
let CRC=null;
function crc32(b){if(!CRC){CRC=new Uint32Array(256);for(let n=0;n<256;n++){let c=n;for(let k=0;k<8;k++)c=c&1?0xEDB88320^(c>>>1):c>>>1;CRC[n]=c}}
 let c=0xFFFFFFFF;for(const x of b)c=CRC[(c^x)&255]^(c>>>8);return (c^0xFFFFFFFF)>>>0}
// Store the resolution (pHYs chunk) so Word and LaTeX place the PNG at its print size.
function pngDPI(png,dpi){
 const ppm=Math.round(dpi/.0254),dv=new DataView(png.buffer,png.byteOffset,png.byteLength),parts=[png.subarray(0,8)];
 for(let o=8;o<png.length;){const len=dv.getUint32(o),type=String.fromCharCode(...png.subarray(o+4,o+8)),end=o+12+len;
  if(type!=='pHYs')parts.push(png.subarray(o,end));
  if(type==='IHDR'){const c=new Uint8Array(21),cv=new DataView(c.buffer);cv.setUint32(0,9);c.set([112,72,89,115],4);
   cv.setUint32(8,ppm);cv.setUint32(12,ppm);c[16]=1;cv.setUint32(17,crc32(c.subarray(4,17)));parts.push(c)}
  o=end}
 const out=new Uint8Array(parts.reduce((s,p)=>s+p.length,0));let k=0;for(const p of parts){out.set(p,k);k+=p.length}
 return out}
async function figPNG(M,dpi){
 const url=URL.createObjectURL(new Blob([figSVG(M)],{type:'image/svg+xml'})),img=new Image();
 try{await new Promise((ok,bad)=>{img.onload=ok;img.onerror=bad;img.src=url})}finally{setTimeout(()=>URL.revokeObjectURL(url),0)}
 const k=dpi/72,cv=el('canvas');cv.width=Math.round(M.W*k);cv.height=Math.round(M.H*k);
 const g=cv.getContext('2d');g.fillStyle='#ffffff';g.fillRect(0,0,cv.width,cv.height);g.drawImage(img,0,0,cv.width,cv.height);
 const blob=await new Promise(ok=>cv.toBlob(ok,'image/png'));
 return pngDPI(new Uint8Array(await blob.arrayBuffer()),dpi)}
let figOpen=false;
const figCols=()=>+(document.querySelector('input[name=figw]:checked')?.value||1);
function figUpdate(){if(!figOpen)return;const M=figModel(figCols());
 $('figPrev').innerHTML=M?figSVG(M):'<p class="cap">No points in this view. Change the filters or reset the zoom.</p>';
 document.querySelectorAll('.figfmt button').forEach(b=>{b.disabled=!M})}
function figToggle(show=!figOpen){figOpen=show;const pan=$('figPanel');pan.hidden=!show;$('figBtn').setAttribute('aria-expanded',String(show));
 if(!show)return;unpin();closeMS();figUpdate();pan.style.right='0';const left=pan.getBoundingClientRect().left;if(left<12)pan.style.right=(left-12)+'px'}
async function figSave(f){const cols=figCols(),M=figModel(cols);if(!M)return;
 const name=`optical-${S.toLowerCase()}-${$('ay').value}-vs-${$('ax').value}${cols===2?'-double':''}.${f}`;
 if(f==='svg')download('<?xml version="1.0" encoding="UTF-8"?>\n'+figSVG(M),name,'image/svg+xml');
 else if(f==='pdf')download(figPDF(M),name,'application/pdf');
 else download(await figPNG(M,600),name,'image/png')}
function render(){
 unpin();
 const F=filtered();
 $('recordCount').textContent=F.length;
 $('empty').hidden=!!F.length;
 $('exp').disabled=$('expTable').disabled=!F.length;
 stats(F);plot(F);dsRender(F);venues(F);table(F);hidbar();saveState();
}
// The address keeps the current view (#s=TX&x=...&y=...), so a copied link or a bookmark reopens it.
const MSK={type:'fType',link:'fLink',group:'fGroup',venue:'fVenue',mod:'fMod'};
let ready=false;
function stateHash(){
 const p=new URLSearchParams(),X=$('ax').value,Y=$('ay').value;
 p.set('s',S);p.set('x',X);p.set('y',Y);
 if($('lx').checked!==axisInfo(X)[2])p.set('lx',+$('lx').checked);
 if($('ly').checked!==axisInfo(Y)[2])p.set('ly',+$('ly').checked);
 if($('fY0').selectedIndex>0)p.set('from',$('fY0').value);
 if($('fY1').selectedIndex<$('fY1').options.length-1)p.set('to',$('fY1').value);
 if($('fQ').value.trim())p.set('q',$('fQ').value.trim());
 if($('fPrim').checked)p.set('one',1);if($('front').checked)p.set('front',1);if($('labels').checked)p.set('labels',1);
 for(const [k,id] of Object.entries(MSK))if(MS[id]&&!isAll(id)){const v=[...MS[id].sel];if(v.length)v.forEach(x=>p.append(k,x));else p.set(k,'')}
 if($('dsColor').value!=='group')p.set('dsc',$('dsColor').value);if(dsView&&dsView!=='3d')p.set('dsv',dsView);
 if($('dsMin').value!=='1')p.set('dsmin',$('dsMin').value);if(!$('dsArrows').checked)p.set('arrows',0);if($('dsDrop').checked)p.set('drop',1);
 if(zoom&&zoom.X===X&&zoom.Y===Y&&zoom.lx===$('lx').checked&&zoom.ly===$('ly').checked)
  p.set('zoom',[zoom.x0,zoom.x1,zoom.y0,zoom.y1].map(v=>+v.toPrecision(5)).join(','));
 return p.toString();
}
function saveState(){if(!ready)return;const h='#'+stateHash();if(location.hash!==h)try{history.replaceState(null,'',h)}catch(e){}}
function loadState(hash){
 if(!hash.includes('='))return false;
 const p=new URLSearchParams(hash.slice(1)),s=p.get('s');
 if(['ALL',...SHEETS].includes(s)&&s!==S)setSheet(s,true);
 for(const [k,id] of [['x','ax'],['y','ay']])if(p.has(k)&&axisInfo(p.get(k)))$(id).value=p.get(k);
 $('lx').checked=p.has('lx')?p.get('lx')==='1':axisInfo($('ax').value)[2];
 $('ly').checked=p.has('ly')?p.get('ly')==='1':axisInfo($('ay').value)[2];
 for(const [k,id] of [['from','fY0'],['to','fY1']])if([...$(id).options].some(o=>o.value===p.get(k)))$(id).value=p.get(k);
 $('fQ').value=p.get('q')||'';$('fPrim').checked=p.get('one')==='1';
 $('front').checked=p.get('front')==='1';$('labels').checked=p.get('labels')==='1';
 $('dsColor').value=p.get('dsc')==='year'?'year':'group';$('dsMin').value=['0','10'].includes(p.get('dsmin'))?p.get('dsmin'):'1';$('dsArrows').checked=p.get('arrows')!=='0';$('dsDrop').checked=p.get('drop')==='1';
 if(DS_VIEWS[p.get('dsv')]){[dsYaw,dsPitch]=DS_VIEWS[p.get('dsv')];dsSetView(p.get('dsv'))}
 for(const [k,id] of Object.entries(MSK))if(p.has(k)&&MS[id])MS[id].choose(p.getAll(k).filter(v=>MS[id].vals.includes(v)));
 const zv=(p.get('zoom')||'').split(',').map(Number);
 if(zv.length===4&&zv.every(isFinite)&&zv[0]<zv[1]&&zv[2]<zv[3])
  zoom={X:$('ax').value,Y:$('ay').value,lx:$('lx').checked,ly:$('ly').checked,x0:zv[0],x1:zv[1],y0:zv[2],y1:zv[3]};
 render();return true;
}
async function share(){
 const url=location.href.split('#')[0]+'#'+stateHash(),label=$('share').querySelector('span');let ok=false;
 try{await navigator.clipboard.writeText(url);ok=true}catch(e){
  const t=el('textarea');t.value=url;t.style.position='fixed';t.style.opacity='0';document.body.append(t);t.select();
  try{ok=document.execCommand('copy')}catch(_){}t.remove()}
 if(!ok)try{history.replaceState(null,'','#'+stateHash())}catch(e){}
 label.textContent=ok?'Link copied':'Copy the address bar';setTimeout(()=>{label.textContent='Copy link'},ok?1800:3500);
}
function foot(){const f=$('foot'),M=P.meta;f.textContent='';
 const sec=(h,items)=>{f.append(el('h3',{},h));const ul=el('ul');items.forEach(t=>ul.append(el('li',{},t)));f.append(ul)};
 sec('Scope',[`Included: TIAs and optical receiver front-ends, VCSEL/laser/modulator drivers, optical transmitters (EIC+PIC), complete optical links and transceivers incl. PAM4/coherent DSP line-side chips, burst-mode PON and free-space/visible-light links.`,
  `Excluded: optical clocking, photonic devices without electronics, and electrical-only SerDes/CDR/retimer/ADC components (kept as "related" in the Screening sheet).`,
  `Screening of the ISSCC/JSSC full-text keyword hits and of the Crossref title/abstract candidates from the other venues: ${M.screen.include||0} included, ${M.screen.related||0} related, ${M.screen.exclude||0} excluded. Three JSSC papers under IEEE notices of violation of publication principles (2006-2007) are excluded.`,
  `RFIC and IEDM were searched for 2007–2026. Only published designs appear in the plots. The Screening sheet also lists related device and platform papers.`]);
 sec('Conventions',[`One row per published design point; papers with several operating points have extra rows (suffix -b, -c).`,
  `Rate is per lane (coherent drivers/TIAs: raw rate per I or Q tributary; coherent TRX: per wavelength). Power and energy are for the blocks named in Power scope; laser power is excluded unless Laser incl = Y.`,
  `Energy (pJ/b) is the reported value, or power / rate when only power is given (Energy basis column).`,
  `"One point per chip" hides the other versions of the same chip, e.g. a VLSI or ISSCC paper and its JSSC extension (Same_chip column); the version read in full, then the one with more numbers, stays (journal on a tie).`,
  `Notes identify calculated symbol rates and the modulation used. For mixed formats, read the test conditions before comparing rates.`,
  `Design space: symbol rate (log), bits per symbol and parallel lanes (log2). Bits per symbol is lane rate / symbol rate rounded to the nearest format level (NRZ 1, PAM4 2, PAM6 2.6, PAM8 3, 16QAM 4); rows with only one of the two use their stated single format. Lanes is the Lanes column, else Wavelengths per fiber, else 1. Designs without a symbol rate or a single format are left out.`,
  `Download figure saves the current view in IEEE style (Times, 8 pt, boxed axes, 3.5 in or 7.16 in wide) as vector PDF, editable SVG or 600 dpi PNG. The PDF does not embed its standard fonts.`,
  `Values come from the papers' full text where available, otherwise from the abstract. The Evidence column of the workbook and the CSV files records the source of each row; per-value check results are in data/verification/crosscheck.csv.`]);
 sec('Status',[`Built ${M.built}.`,
  `${M.warnings} validation warnings remain. Run python scripts/validate.py for the list.`,
  `Source of truth: xls/OpticalSurvey.xlsx. Regenerate with python scripts/build.py. Inspired by B. Murmann, "ADC Performance Survey" (github.com/bmurmann/ADC-survey); not affiliated with IEEE.`]);
 if(M.plots&&M.plots.length&&location.protocol==='file:'){f.append(el('h3',{},'Static plots (plots/)'));const g=el('div',{class:'gallery'});M.plots.forEach(p=>{const a=el('a',{href:`../plots/${p}.svg`,target:'_blank'});a.append(el('img',{src:`../plots/${p}.png`,alt:p.replace(/_/g,' ')}));g.append(a)});f.append(g)}
}
const all=P.rows.ALL,years=all.map(r=>r.Year);
$('summary').replaceChildren(...[`${all.length} design points`,`${papers(all).size} papers`,`${Math.min(...years)}–${Math.max(...years)}`,`Updated ${P.meta.built}`].map(t=>el('span',{class:'hchip'},t)));
// Header art: a PAM4 eye drawn from seeded random symbol sequences.
{const W=720,H=220,lv=[34,84,134,184],ui=120;let seed=11;const rnd=()=>(seed=seed*16807%2147483647)/2147483647;let d='',hi='';
 for(let k=0;k<34;k++){let a=lv[Math.floor(rnd()*4)]+(rnd()-.5)*6,x=-ui/2,s=`M${x},${a.toFixed(1)}`;
  for(let i=0;i<8;i++){const b=lv[Math.floor(rnd()*4)]+(rnd()-.5)*6,j=(rnd()-.5)*8,m=x+ui/2+j;s+=`C${m.toFixed(1)},${a.toFixed(1)} ${m.toFixed(1)},${b.toFixed(1)} ${(x+ui).toFixed(1)},${b.toFixed(1)}`;a=b;x+=ui}
  if(k<2)hi+=s;else d+=s}
 const art=sv('svg',{class:'eye',viewBox:`0 0 ${W} ${H}`,preserveAspectRatio:'xMaxYMid slice','aria-hidden':'true'});
 art.append(sv('path',{d,fill:'none',stroke:'#cfe0ff','stroke-opacity':.2,'stroke-width':1.1}),sv('path',{d:hi,fill:'none',stroke:'#8ff0d6','stroke-opacity':.75,'stroke-width':1.6}));
 document.querySelector('header').prepend(art)}
function themeIcon(){const d=dark(),b=$('theme');b.setAttribute('aria-label',d?'Switch to light theme':'Switch to dark theme');b.title=b.getAttribute('aria-label');
 b.innerHTML=d?'<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M5.3 18.7l1.4-1.4M17.3 6.7l1.4-1.4"/></svg>'
  :'<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z"/></svg>'}
$('theme').onclick=()=>{const t=dark()?'light':'dark';document.documentElement.dataset.theme=t;try{localStorage.setItem('ots.theme',t)}catch(e){}themeIcon();render()};
['ALL',...SHEETS].forEach(s=>{
 const b=el('button',{class:'tab','data-s':s,title:P.names[s]||'All design points'},s==='ALL'?'All':s);
 b.append(el('span',{},P.rows[s].length));b.onclick=()=>setSheet(s);$('tabs').append(b);
});
function reset(){
 $('fQ').value='';$('fPrim').checked=false;zoom=null;setSheet(S,true);
}
$('reset').onclick=$('clearEmpty').onclick=reset;
$('more').onclick=()=>{expanded=!expanded;venues(filtered())};
$('clearGroup').onclick=()=>pickVenue();
['fY0','fY1','fPrim','lx','ly'].forEach(id=>$(id).addEventListener('change',()=>{
 if(+$('fY0').value>+$('fY1').value)$(id==='fY0'?'fY1':'fY0').value=$(id).value;
 render();
}));
document.addEventListener('pointerdown',e=>{closeMS(e.target.closest('.ms'));if(pin&&!e.target.closest('.plotbox'))unpin();if(figOpen&&!e.target.closest('#figdl'))figToggle(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape'){closeMS();unpin();if(figOpen){figToggle(false);$('figBtn').focus()}}});
['ax','ay'].forEach(id=>$(id).addEventListener('change',()=>{
 $(id==='ax'?'lx':'ly').checked=axisInfo($(id).value)[2];render();
}));
$('fQ').addEventListener('input',render);
$('exp').onclick=$('expTable').onclick=()=>exportCSV();
$('plot').addEventListener('pointermove',hover);
$('plot').addEventListener('pointerleave',()=>{if(!pin)$('tip').style.display='none'});
$('plot').addEventListener('click',click);
$('plot').addEventListener('pointerdown',dragStart);
$('plot').addEventListener('pointerup',dragEnd);
$('plot').addEventListener('pointercancel',()=>{drag=null;$('zrect')?.remove()});
$('plot').addEventListener('dblclick',()=>{if(zoom){zoom=null;render()}});
$('unzoom').onclick=()=>{zoom=null;render()};
['front','labels'].forEach(id=>$(id).addEventListener('change',render));
$('share').onclick=share;
$('figBtn').onclick=()=>figToggle();
document.querySelectorAll('input[name=figw]').forEach(i=>i.addEventListener('change',figUpdate));
document.querySelectorAll('.figfmt button').forEach(b=>{b.onclick=()=>figSave(b.dataset.f)});
matchMedia('(prefers-color-scheme: dark)').addEventListener('change',()=>{themeIcon();render()});
document.querySelector('a[href="#methods"]').onclick=()=>{$('methods').open=true};
function start(){
const startHash=location.hash;
themeIcon();dsInit();foot();setSheet('ALL');
// Old bookmarks: #rfic-iedm was a separate button; it is now a Venue filter.
loadState(startHash==='#rfic-iedm'?'#venue=RFIC&venue=IEDM':startHash);
ready=true;
// The entrance animation plays once; later re-renders replace the tiles without it.
setTimeout(()=>document.querySelector('.viz-root').classList.add('settled'),900);
let lastWidth=$('plot').clientWidth;
new ResizeObserver(()=>{
 const w=$('plot').clientWidth;
 if(w!==lastWidth&&w){lastWidth=w;unpin();plot(filtered())}
}).observe($('plot'));
}
