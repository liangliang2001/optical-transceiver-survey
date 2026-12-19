// ============================================================================ design space (3D)
// Each design at its symbol rate (x, log), bits per symbol (y) and parallel lanes (z, log2): the
// "fast and narrow vs. slow and wide" picture. Orthographic view; drag or use the arrow keys to rotate.
const DS_L6=Math.log2(6),DS_LEVELS=[1,2,DS_L6,3,4,5,6,8];
const DS_NAME=new Map([[1,'NRZ'],[2,'PAM4'],[DS_L6,'PAM6'],[3,'PAM8'],[4,'16QAM']]);
// Single formats whose bits per symbol are unambiguous; used only when a row lacks rate or symbol rate.
const DS_MOD={NRZ:1,OOK:1,PAM2:1,BPSK:1,Manchester:1,duobinary:1,PAM4:2,QPSK:2,PAM6:DS_L6,PAM8:3,'PAM-8':3,'16QAM':4};
const DS_VIEWS={'3d':[-0.55,0.36],xy:[0,0],xz:[0,Math.PI/2],zy:[Math.PI/2,0]};
const DS_AX=1.5,DS_AY=1,DS_AZ=1.35,DS_EXT=1.1;
const DS_RAMP={light:['#84b9f3','#519ced','#257de0','#1b64be','#0f4a96','#0e3d7e'],dark:['#1757ac','#2370cd','#338ced','#6aabf1','#9dc8f7','#cce3fd']};
const dsBits=b=>(DS_NAME.has(b)?DS_NAME.get(b)+': ':'')+(+b.toFixed(1));
const dsEsc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const n1=v=>(+v).toFixed(1);
const DSC=new Map();
function dsOf(r){
 if(DSC.has(r))return DSC.get(r);
 const rate=r.Rate_Gbps,mod=r.Modulation||'';let baud=r.Baud_GBd,bits=null,q=null,derived=false;
 if(isNum(baud)&&baud>0&&isNum(rate)&&rate>0){q=rate/baud;bits=DS_LEVELS.reduce((a,b)=>Math.abs(b-q)<Math.abs(a-q)?b:a)}
 else if(isNum(baud)&&baud>0&&DS_MOD[mod])bits=DS_MOD[mod];
 else if(isNum(rate)&&rate>0&&DS_MOD[mod]){bits=DS_MOD[mod];baud=rate/bits;derived=true}
 let d=null;
 if(bits){const L=isNum(r.Lanes)&&r.Lanes>0?r.Lanes:isNum(r.WDM_ch)&&r.WDM_ch>0?r.WDM_ch:null;
  d={r,baud,bits,q,derived,lanes:L||1,lanesStated:!!L,agg:isNum(r.Agg_Gbps)?r.Agg_Gbps:isNum(rate)&&L?rate*L:null}}
 DSC.set(r,d);return d}
let dsYaw=DS_VIEWS['3d'][0],dsPitch=DS_VIEWS['3d'][1],dsView='3d',dsAnim=0,dsSpinId=0,dsDrag=null,dsHot=null,dsPin=null;
let dsSet=[],dsF=[],dsDom=null,dsPts=[],dsM=null,dsSeen=true,dsLow=0;
const dsReduce=matchMedia('(prefers-reduced-motion: reduce)');
function dsRender(F){
 const min=+$('dsMin').value||0,all=F.filter(r=>!hidden.has(r.ID)).map(dsOf).filter(Boolean);
 dsF=F;dsSet=all.filter(d=>d.baud>=min);dsLow=all.length-dsSet.length;
 if(dsPin&&!dsSet.includes(dsPin))dsPin=null;
 if(dsHot&&!dsSet.includes(dsHot))dsHot=null;
 const B=dsSet.map(d=>d.baud),L=dsSet.map(d=>d.lanes),Y=dsSet.map(d=>d.bits);
 const b0=B.length?Math.min(...B)/1.35:1,b1=B.length?Math.max(...B)*1.35:300;
 const lmax=Math.max(1,...L),ltop=2**Math.max(3,Math.ceil(Math.log2(lmax)-1e-9)+1);
 const levels=[...new Set([1,2,DS_L6,3,...Y])].sort((a,b)=>a-b);
 dsDom={b0,b1,ltop,ytop:Math.max(3,...Y)+.55,levels,
  xt:[.001,.01,.1,1,10,28,56,112,224].filter(v=>v>=b0&&v<=b1),zt:[...Array(Math.log2(ltop)+1).keys()].map(e=>2**e)};
 dsLegend();dsSide();dsCaption();dsFrame();
}
const dsX=b=>DS_AX*Math.log(b/dsDom.b0)/Math.log(dsDom.b1/dsDom.b0);
const dsY=v=>DS_AY*v/dsDom.ytop;
const dsZ=l=>DS_AZ*Math.log2(l)/Math.log2(dsDom.ltop);
function dsP(x,y,z,M){const X=x-M.cx,Y=y-M.cy,Z=z-M.cz,x1=X*M.c+Z*M.s,z1=-X*M.s+Z*M.c;return [M.ox+M.k*x1,M.oy-M.k*(Y*M.cp-z1*M.sp),Y*M.sp+z1*M.cp]}
// Scale and centre the box and the three axis tips inside the margins for the current angle.
function dsCam(W,H,m){
 const M={c:Math.cos(dsYaw),s:Math.sin(dsYaw),cp:Math.cos(dsPitch),sp:Math.sin(dsPitch),cx:DS_AX/2,cy:DS_AY/2,cz:DS_AZ/2,k:1,ox:0,oy:0,W,H};
 let x0=Infinity,x1=-Infinity,y0=Infinity,y1=-Infinity;
 const pts=[[DS_AX*DS_EXT,0,0],[0,DS_AY*DS_EXT,0],[0,0,DS_AZ*DS_EXT]];
 for(const x of [0,DS_AX])for(const y of [0,DS_AY])for(const z of [0,DS_AZ])pts.push([x,y,z]);
 for(const q of pts){const [a,b]=dsP(...q,M);x0=Math.min(x0,a);x1=Math.max(x1,a);y0=Math.min(y0,b);y1=Math.max(y1,b)}
 M.k=Math.min((W-m.l-m.r)/Math.max(x1-x0,1e-6),(H-m.t-m.b)/Math.max(y1-y0,1e-6));
 M.ox=m.l+((W-m.l-m.r)-M.k*(x1-x0))/2-M.k*x0;M.oy=m.t+((H-m.t-m.b)-M.k*(y1-y0))/2-M.k*y0;
 return M}
function dsTheme(exp){
 if(exp)return {ink:'#132a46',ink2:'#526379',grid:'#e3e9f0',axis:'#a7b5c6',wash:'#f3f6fa',surface:'#ffffff',accent:'#1d5cb8',C:P.light,dark:false};
 return {ink:css('--ink'),ink2:css('--ink2'),grid:css('--grid'),axis:css('--axis'),wash:css('--wash'),surface:css('--surface'),accent:css('--accent'),C:colors(),dark:dark()}}
const dsHex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
function dsRamp(R,t){const x=Math.max(0,Math.min(1,t))*(R.length-1),i=Math.min(R.length-2,Math.floor(x)),f=x-i,a=dsHex(R[i]),b=dsHex(R[i+1]);
 return '#'+a.map((v,j)=>Math.round(v+(b[j]-v)*f).toString(16).padStart(2,'0')).join('')}
function dsYears(){const ys=dsSet.map(d=>d.r.Year);return ys.length?[Math.min(...ys),Math.max(...ys)]:[0,1]}
function dsColorOf(d,T,yr){
 if($('dsColor').value==='year'){const [a,b]=yr;return dsRamp(T.dark?DS_RAMP.dark:DS_RAMP.light,b>a?(d.r.Year-a)/(b-a):1)}
 return T.C[Math.max(0,P.groups[S].indexOf(cgroup(d.r)))]}
function dsMarker(shape,x,y,r,a){
 const k=r/5.5;
 if(shape==='circle')return `<circle cx="${n1(x)}" cy="${n1(y)}" r="${n1(r)}" ${a}/>`;
 if(shape==='square')return `<rect x="${n1(x-5*k)}" y="${n1(y-5*k)}" width="${n1(10*k)}" height="${n1(10*k)}" rx="1.5" ${a}/>`;
 const p=shape==='diamond'?[[0,-6.5],[6.5,0],[0,6.5],[-6.5,0]]:[[0,-6.5],[6,4.5],[-6,4.5]];
 return `<polygon points="${p.map(([u,v])=>n1(x+u*k)+','+n1(y+v*k)).join(' ')}" ${a}/>`}
// The SVG body for the current angle. exp: export (light colours, no hover state, own legend).
function dsSVG(W,H,T,exp){
 const D=dsDom,narrow=W<600,m=narrow?{l:62,r:18,t:34,b:52}:{l:88,r:40,t:44,b:66};
 const M=dsCam(W,H,m),P3=(x,y,z)=>dsP(x,y,z,M),o=[];
 const pt=p=>n1(p[0])+','+n1(p[1]);
 const line=(a,b,at)=>o.push(`<line x1="${n1(a[0])}" y1="${n1(a[1])}" x2="${n1(b[0])}" y2="${n1(b[1])}" ${at}/>`);
 const poly=(ps,at)=>o.push(`<polygon points="${ps.map(pt).join(' ')}" ${at}/>`);
 const text=(p,s,at='')=>o.push(`<text x="${n1(p[0])}" y="${n1(p[1])}" ${at}>${dsEsc(s)}</text>`);
 const fs=narrow?11:12.5;
 // Far walls: the side of each axis that faces away from the viewer.
 const xw=-M.s*M.cp>=0?0:DS_AX,yw=M.sp>=0?0:DS_AY,zw=M.c*M.cp>=0?0:DS_AZ;
 const wall=`fill="${T.wash}" fill-opacity="${T.dark?.55:.8}" stroke="${T.axis}" stroke-opacity=".5"`;
 poly([[xw,0,0],[xw,DS_AY,0],[xw,DS_AY,DS_AZ],[xw,0,DS_AZ]].map(p=>P3(...p)),wall);
 poly([[0,yw,0],[DS_AX,yw,0],[DS_AX,yw,DS_AZ],[0,yw,DS_AZ]].map(p=>P3(...p)),wall);
 poly([[0,0,zw],[DS_AX,0,zw],[DS_AX,DS_AY,zw],[0,DS_AY,zw]].map(p=>P3(...p)),wall);
 const g=`stroke="${T.axis}" stroke-opacity=".38"`;
 for(const v of D.xt){const x=dsX(v);line(P3(x,yw,0),P3(x,yw,DS_AZ),g);line(P3(x,0,zw),P3(x,DS_AY,zw),g)}
 for(const v of D.levels){const y=dsY(v);line(P3(xw,y,0),P3(xw,y,DS_AZ),g);line(P3(0,y,zw),P3(DS_AX,y,zw),g)}
 for(const v of D.zt){const z=dsZ(v);line(P3(xw,0,z),P3(xw,DS_AY,z),g);line(P3(0,yw,z),P3(DS_AX,yw,z),g)}
 // Trend arrows, drawn flat in the lanes = 1 wall and in the floor.
 const labels=[];
 if($('dsArrows').checked){
  const arrow=(S0,E0,perp,label,flip)=>{
   const d=[E0[0]-S0[0],E0[1]-S0[1],E0[2]-S0[2]],len=Math.hypot(...d),u=d.map(v=>v/len),hl=.17,hw=.045,hh=.105;
   const at=(p,a,b)=>[p[0]+u[0]*a+perp[0]*b,p[1]+u[1]*a+perp[1]*b,p[2]+u[2]*a+perp[2]*b];
   const ps=[at(S0,0,hw),at(S0,len-hl,hw),at(S0,len-hl,hh),E0,at(S0,len-hl,-hh),at(S0,len-hl,-hw),at(S0,0,-hw)].map(p=>P3(...p));
   const a=P3(...S0),b=P3(...E0),sl=Math.hypot(b[0]-a[0],b[1]-a[1]),w0=P3(...at(S0,0,hh)),w1=P3(...at(S0,0,-hh));
   if(sl<40||Math.hypot(w1[0]-w0[0],w1[1]-w0[1])<9)return;
   poly(ps,`fill="${T.ink2}" fill-opacity=".09" stroke="${T.ink2}" stroke-opacity=".7" stroke-width="1.4" stroke-linejoin="round"`);
   let ang=Math.atan2(b[1]-a[1],b[0]-a[0])*180/Math.PI;if(ang>90)ang-=180;if(ang<-90)ang+=180;
   const mid=P3(...at(S0,len*.45,(flip?-1:1)*(hh+.05)));
   labels.push(`<text paint-order="stroke" stroke="${T.surface}" stroke-width="4" stroke-linejoin="round" x="${n1(mid[0])}" y="${n1(mid[1])}" transform="rotate(${n1(ang)} ${n1(mid[0])} ${n1(mid[1])})" text-anchor="middle" dy=".35em" fill="${T.ink2}" font-size="${fs+1.5}" font-weight="700" font-style="italic" letter-spacing=".02em">${label}</text>`)};
  const s1=[DS_AX*.3,DS_AY*.6,0],e1=[DS_AX*.74,DS_AY*.97,0],v1=[e1[0]-s1[0],e1[1]-s1[1]],l1=Math.hypot(...v1);
  arrow(s1,e1,[-v1[1]/l1,v1[0]/l1,0],'Fast and narrow',false);
  arrow([DS_AX*.3,0,DS_AZ*.2],[DS_AX*.4,0,DS_AZ*.95],(()=>{const a=DS_AZ*.75,b=DS_AX*.1,l=Math.hypot(a,b);return [a/l,0,-b/l]})(),'Slow and wide',true);
 }
 // Axes from the origin, as in the classic picture.
 const O=P3(0,0,0),C=P3(DS_AX/2,DS_AY/2,DS_AZ/2),boxes=[];
 const free=(x,y,s,anchor)=>{const w=s.length*fs*.58+4,h=fs+2,l=anchor==='end'?x-w:anchor==='middle'?x-w/2:x,b={l,t:y-h/2,r:l+w,b:y+h/2};
  if(boxes.some(o=>b.l<o.r&&o.l<b.r&&b.t<o.b&&o.t<b.b))return false;boxes.push(b);return true};
 const axis=(end,ticks,title,kind)=>{
  const E=P3(...end),dx=E[0]-O[0],dy=E[1]-O[1],len=Math.hypot(dx,dy);
  if(len<28)return;
  const u=[dx/len,dy/len];let nrm=[-u[1],u[0]];
  if((nrm[0]*(O[0]-C[0])+nrm[1]*(O[1]-C[1]))<0)nrm=[-nrm[0],-nrm[1]];
  line(O,E,`stroke="${T.ink}" stroke-width="2"`);
  poly([E,[E[0]-u[0]*12+nrm[0]*5,E[1]-u[1]*12+nrm[1]*5],[E[0]-u[0]*12-nrm[0]*5,E[1]-u[1]*12-nrm[1]*5]],`fill="${T.ink}"`);
  const tn=kind==='z'?[-nrm[0],-nrm[1]]:nrm,anchor=Math.abs(tn[0])<.35?'middle':tn[0]<0?'end':'start';
  let last=null;
  for(const [p3,s] of ticks){const p=P3(...p3);
   line([p[0]-nrm[0]*4,p[1]-nrm[1]*4],[p[0]+nrm[0]*4,p[1]+nrm[1]*4],`stroke="${T.ink}" stroke-width="1.4"`);
   if(last&&Math.hypot(p[0]-last[0],p[1]-last[1])<(kind==='y'?13:Math.abs(u[0])>.7?s.length*6.5+8:15))continue;
   const q=[p[0]+tn[0]*11,p[1]+tn[1]*11];if(!free(q[0],q[1],s,anchor))continue;
   last=p;text(q,s,`text-anchor="${anchor}" dy=".35em" fill="${T.ink}" font-size="${fs}" font-weight="${kind==='y'?600:500}"`)}
  if(kind==='y')text([E[0],E[1]-14],title,`text-anchor="middle" fill="${T.ink}" font-size="${fs+2}" font-weight="700"`);
  else{const off=kind==='z'?(narrow?16:20):(narrow?32:38),f=kind==='z'?.6:.5,mid=[O[0]+(E[0]-O[0])*f+nrm[0]*off,O[1]+(E[1]-O[1])*f+nrm[1]*off];
   let ang=Math.atan2(dy,dx)*180/Math.PI;if(ang>90)ang-=180;if(ang<-90)ang+=180;
   o.push(`<text x="${n1(mid[0])}" y="${n1(mid[1])}" transform="rotate(${n1(ang)} ${n1(mid[0])} ${n1(mid[1])})" text-anchor="middle" dy=".35em" fill="${T.ink}" font-size="${fs+2}" font-weight="700">${dsEsc(title)}</text>`)}};
 axis([DS_AX*DS_EXT,0,0],D.xt.map(v=>[[dsX(v),0,0],tickFmt(v,true)]),'Symbol rate (GBd)','x');
 axis([0,DS_AY*DS_EXT,0],D.levels.map(v=>[[0,dsY(v),0],dsBits(v)]),'Bits / symbol','y');
 axis([0,0,DS_AZ*DS_EXT],D.zt.map(v=>[[0,0,dsZ(v)],String(v)]),'Lanes: wavelengths or fibers','z');
 // Points, far to near, smaller and lighter with distance.
 const yr=dsYears(),pts=dsSet.map(d=>{const p=P3(dsX(d.baud),dsY(d.bits),dsZ(d.lanes));return {d,x:p[0],y:p[1],z:p[2]}}).sort((a,b)=>a.z-b.z);
 const zmin=pts.length?pts[0].z:0,zr=(pts.length?pts.at(-1).z:1)-zmin||1,base=narrow?4.4:5.8;
 if($('dsDrop').checked)for(const p of pts){const d=p.d;line([p.x,p.y],P3(dsX(d.baud),yw,dsZ(d.lanes)),`stroke="${T.axis}" stroke-opacity=".55"`)}
 for(const p of pts){const t=(p.z-zmin)/zr,r=base*(.78+.42*t);
  o.push(dsMarker(shapeOf(p.d.r),p.x,p.y,r,`fill="${dsColorOf(p.d,T,yr)}" fill-opacity="${(.5+.5*t).toFixed(2)}" stroke="${T.surface}" stroke-width="1.5"`));p.r=r}
 o.push(...labels);
 if(!exp){
  dsPts=pts;dsM=M;
  for(const d of [dsHot,dsPin]){if(!d||(d===dsHot&&dsPin))continue;const p=pts.find(q=>q.d===d);if(!p)continue;
   const x=dsX(d.baud),y=dsY(d.bits),z=dsZ(d.lanes),dash=`stroke="${T.accent}" stroke-width="1.3" stroke-dasharray="4 3"`;
   for(const q of [P3(xw,y,z),P3(x,yw,z),P3(x,y,zw)]){line([p.x,p.y],q,dash);o.push(`<circle cx="${n1(q[0])}" cy="${n1(q[1])}" r="2.6" fill="${T.accent}"/>`)}
   o.push(`<circle cx="${n1(p.x)}" cy="${n1(p.y)}" r="${n1(p.r+5)}" fill="none" stroke="${T.ink}" stroke-width="1.6"/>`)}
 }
 if(!pts.length)text([W/2,H/2],dsF.length?'None of these designs states a symbol rate or a single modulation format.':'No designs match these filters.',`text-anchor="middle" fill="${T.ink2}" font-size="13"`);
 return o.join('')}
function dsFrame(){
 const svg=$('ds');if(!svg||!dsDom)return;
 const W=Math.max(320,Math.round(svg.clientWidth||900)),H=W<600?Math.round(Math.max(300,W*.92)):Math.round(Math.min(760,Math.max(500,W*.78)));
 svg.setAttribute('viewBox',`0 0 ${W} ${H}`);svg.innerHTML=dsSVG(W,H,dsTheme(false),false);dsTipPlace()}
function dsSetView(v){dsView=v;document.querySelectorAll('#dsViews button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.v===v)))}
function dsGo(v){
 const [y1,p1]=DS_VIEWS[v],y0=dsYaw,p0=dsPitch,dy=((y1-y0+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI;
 dsSpin(false);dsSetView(v);cancelAnimationFrame(dsAnim);
 const T=dsReduce.matches?0:650,t0=performance.now();
 const step=now=>{const t=T?Math.min(1,(now-t0)/T):1,e=t<.5?4*t*t*t:1-(-2*t+2)**3/2;
  dsYaw=y0+dy*e;dsPitch=p0+(p1-p0)*e;dsFrame();if(t<1)dsAnim=requestAnimationFrame(step);else saveState()};
 dsAnim=requestAnimationFrame(step)}
function dsSpin(on){
 $('dsSpin').checked=on;cancelAnimationFrame(dsSpinId);if(!on)return;
 cancelAnimationFrame(dsAnim);dsSetView(null);let last=performance.now();
 const step=now=>{if(dsSeen&&!document.hidden){dsYaw+=Math.min(50,now-last)*.00032;dsFrame()}last=now;dsSpinId=requestAnimationFrame(step)};
 dsSpinId=requestAnimationFrame(step)}
function dsNearest(ev){
 const b=$('ds').getBoundingClientRect();if(!dsM||!b.width)return null;
 const k=dsM.W/b.width,px=(ev.clientX-b.left)*k,py=(ev.clientY-b.top)*k;let best=null,bd=14*k;
 for(const p of dsPts){const d=Math.hypot(p.x-px,p.y-py);if(d<=bd){bd=d;best=p}}return best}
function dsTipShow(d,pinned){
 const tip=$('dsTip'),r=d.r;tip.textContent='';tip.dataset.id=r.ID;
 tip.append(el('b',{},r.ID),el('div',{style:'margin:2px 0 5px'},r.Title||''));
 const kv=(k,v)=>{const row=el('div');row.append(el('span',{class:'k'},k+': '),document.createTextNode(v));tip.append(row)};
 kv('Symbol rate',`${fmt(d.baud)} GBd`+(d.derived?' (lane rate ÷ bits per symbol)':''));
 kv('Bits per symbol',dsBits(d.bits)+(d.q&&Math.abs(d.q-d.bits)>.02?` (lane rate ÷ symbol rate = ${+d.q.toFixed(2)})`:''));
 kv('Lanes',d.lanesStated?fmt(d.lanes):'not stated, shown as 1');
 if(isNum(r.Rate_Gbps))kv('Lane rate',fmt(r.Rate_Gbps)+' Gb/s');
 if(d.agg)kv('Aggregate',fmt(d.agg)+' Gb/s');
 if(r.Modulation)kv('Modulation',r.Modulation);
 kv(S==='ALL'?'Type · group':'Group',(S==='ALL'?r.Type+' · ':'')+(r.Group||'Not stated'));
 kv('Venue',`${r.Venue} ${r.Year}`);
 if(pinned){const bar=el('div',{class:'tipact'});
  if(r.DOI)bar.append(el('a',{class:'btn',href:'https://doi.org/'+r.DOI,target:'_blank',rel:'noopener'},'Open paper'));
  const t=el('button',{type:'button',class:'btn'},'Show in table');t.onclick=()=>{dsUnpin();showInTable(r.ID)};bar.append(t);
  const x=el('button',{type:'button',class:'x','aria-label':'Close'},'×');x.onclick=dsUnpin;bar.append(x);tip.append(bar)}
 tip.classList.toggle('pinned',pinned);tip.style.display='block';dsTipPlace()}
function dsTipPlace(){
 const tip=$('dsTip');if(tip.style.display!=='block')return;
 const p=dsPts.find(q=>q.d.r.ID===tip.dataset.id),svg=$('ds');if(!p||!dsM){tip.style.display='none';return}
 const box=svg.getBoundingClientRect(),k=box.width/dsM.W,w=tip.offsetWidth,h=tip.offsetHeight;
 let x=p.x*k+16,y=p.y*k+16;if(x+w>box.width)x=p.x*k-16-w;if(y+h>box.height)y=p.y*k-16-h;
 tip.style.left=Math.max(0,Math.min(x,box.width-w))+'px';tip.style.top=Math.max(0,y)+'px'}
function dsUnpin(){dsPin=null;dsHot=null;$('dsTip').style.display='none';$('dsTip').classList.remove('pinned');dsFrame()}
function dsPinTo(d){dsSpin(false);dsPin=d;dsHot=null;dsFrame();dsTipShow(d,true)}
function dsCaption(){
 const out=dsF.filter(r=>!hidden.has(r.ID)&&!dsOf(r)).length,nl=dsSet.filter(d=>!d.lanesStated).length,nh=dsF.filter(r=>hidden.has(r.ID)).length;
 $('dsCap').textContent=`${dsSet.length} of ${dsF.length} placed${dsLow?' · '+dsLow+' below range':''}${nh?' · '+nh+' hidden':''}`;
 $('dsNote').textContent=`Bits per symbol is the lane rate divided by the symbol rate, rounded to the nearest format, so coding and FEC overhead do not split a format (100 Gb/s PAM4 at 53.125 GBd reads 1.88 and sits at 2). Coherent drivers and TIAs count one I or Q tributary. `+
  (dsLow?`${dsLow} slower designs (below ${$('dsMin').value} GBd) are outside the range; choose All to include them. `:'')+(out?`${out} designs without a symbol rate or a single stated format are left out. `:'')+(nl?`${nl} designs with no lane count sit at 1 lane.`:'')}
function dsLegend(){
 const lg=$('dsLegend');lg.textContent='';const T=dsTheme(false);
 if($('dsColor').value==='year'){const [a,b]=dsYears(),R=T.dark?DS_RAMP.dark:DS_RAMP.light;
  const s=el('span');s.append(document.createTextNode(String(a)),el('i',{class:'yearbar',style:`background:linear-gradient(90deg,${R.join(',')})`}),document.createTextNode(String(b)));lg.append(s)}
 else P.groups[S].forEach((g,i)=>{const n=dsSet.filter(d=>cgroup(d.r)===g).length;if(!n)return;const s=el('span'),k=sv('svg',{width:12,height:12});
  k.append(sv('circle',{cx:6,cy:6,r:5,fill:T.C[i]}));s.append(k,document.createTextNode(`${S==='ALL'?`${g} · ${SHORT[g]}`:g} (${n})`));lg.append(s)});
 lg.append(el('span',{class:'shp'},'● ISSCC  ■ JSSC  ▲ Other conference  ◆ Other journal'))}
function dsSide(){
 const box=$('dsSide');box.textContent='';
 const sec=t=>{const s=el('div');s.append(el('h3',{},t));box.append(s);return s};
 const bars=(s,items)=>{const mx=Math.max(1,...items.map(i=>i[1]));for(const [l,n] of items){const row=el('div',{class:'dsbar'}),tr=el('span',{class:'track'});
  tr.append(el('i',{style:`width:${100*n/mx}%`}));row.append(el('span',{},l),tr,el('b',{},String(n)));s.append(row)}};
 const lv=[...new Set(dsSet.map(d=>d.bits))].sort((a,b)=>a-b);
 bars(sec('Bits per symbol'),lv.map(v=>[dsBits(v),dsSet.filter(d=>d.bits===v).length]));
 const L=sec('Parallel lanes');
 bars(L,[[1,1,'1'],[2,4,'2–4'],[5,8,'5–8'],[9,16,'9–16'],[17,1e9,'17 or more']].map(([a,b,l])=>[l,dsSet.filter(d=>d.lanes>=a&&d.lanes<=b).length]).filter((x,i)=>i===0||x[1]));
 const nl=dsSet.filter(d=>!d.lanesStated).length;if(nl)L.append(el('p',{class:'cap'},`${nl} of the single-lane designs state no lane count.`));
 const R=sec('Leaders in view'),list=el('div',{class:'dsrec'});R.append(list);
 const best=f=>dsSet.reduce((a,d)=>f(d)!=null&&(!a||f(d)>f(a))?d:a,null);
 for(const [lab,f,u] of [['Fastest symbol rate',d=>d.baud,'GBd'],['Most lanes',d=>d.lanesStated?d.lanes:null,'lanes'],['Highest aggregate',d=>d.agg,'Gb/s']]){
  const d=best(f);if(!d)continue;const b=el('button',{type:'button',title:`Show ${d.r.ID} in the design space`});
  const left=el('span');left.append(el('small',{},lab),el('span',{},d.r.ID));
  b.append(left,el('span',{class:'v'},`${fmt(f(d))} `));b.lastChild.append(el('small',{},u));
  b.onclick=()=>dsPinTo(d);list.append(b)}
 if(!dsSet.length)box.append(el('p',{class:'cap'},'Nothing to summarise.'))}
async function dsExport(f){
 if(!dsDom)return;
 const W=1200,H=760,T=dsTheme(true),parts=[`<rect width="${W}" height="${H}" fill="#ffffff"/>`];
 parts.push(dsSVG(W,H-56,T,true));
 // Legend: measured items, centred, wrapped onto a second row when needed.
 const ctx=el('canvas').getContext('2d');ctx.font='13px Arial, Helvetica, sans-serif';const items=[];
 if($('dsColor').value==='year'){const [a,b]=dsYears();
  parts.push(`<defs><linearGradient id="yr">${DS_RAMP.light.map((c,i)=>`<stop offset="${i/(DS_RAMP.light.length-1)}" stop-color="${c}"/>`).join('')}</linearGradient></defs>`);
  items.push({t:String(a)},{bar:true},{t:String(b)})}
 else P.groups[S].forEach((g,i)=>{const n=dsSet.filter(d=>cgroup(d.r)===g).length;if(n)items.push({t:`${S==='ALL'?g+' · '+SHORT[g]:g} (${n})`,c:T.C[i]})});
 items.push({t:'● ISSCC  ■ JSSC  ▲ Other conference  ◆ Other journal'});
 for(const it of items)it.w=it.bar?150:(it.c?16:0)+ctx.measureText(it.t).width;
 const rows=[[]];let rw=0;for(const it of items){if(rw+it.w>W-120&&rows.at(-1).length){rows.push([]);rw=0}rows.at(-1).push(it);rw+=it.w+22}
 rows.forEach((row,ri)=>{let x=(W-row.reduce((a,it)=>a+it.w,0)-22*(row.length-1))/2;const y=H-30-(rows.length-1-ri)*20;
  for(const it of row){if(it.bar)parts.push(`<rect x="${n1(x)}" y="${y-10}" width="150" height="10" rx="5" fill="url(#yr)"/>`);
   else{if(it.c)parts.push(`<circle cx="${n1(x+6)}" cy="${y-4}" r="5.5" fill="${it.c}"/>`);parts.push(`<text x="${n1(x+(it.c?16:0))}" y="${y}" font-size="13" fill="${T.ink}">${dsEsc(it.t)}</text>`)}
   x+=it.w+22}});
 parts.push(`<text x="${W-16}" y="${H-10}" text-anchor="end" font-size="10.5" fill="${T.ink2}">Optical Transceiver Survey · ${dsSet.length} designs · built ${P.meta.built}</text>`);
 const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" font-family="Arial, Helvetica, sans-serif">${parts.join('')}</svg>`;
 const name=`optical-${S.toLowerCase()}-design-space.${f}`;
 if(f==='svg'){download('<?xml version="1.0" encoding="UTF-8"?>\n'+svg,name,'image/svg+xml');return}
 const url=URL.createObjectURL(new Blob([svg],{type:'image/svg+xml'})),img=new Image();
 try{await new Promise((ok,bad)=>{img.onload=ok;img.onerror=bad;img.src=url})}finally{setTimeout(()=>URL.revokeObjectURL(url),0)}
 const cv=el('canvas'),k=3;cv.width=W*k;cv.height=H*k;const g=cv.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,cv.width,cv.height);g.drawImage(img,0,0,cv.width,cv.height);
 const blob=await new Promise(ok=>cv.toBlob(ok,'image/png'));download(pngDPI(new Uint8Array(await blob.arrayBuffer()),300),name,'image/png')}
function dsInit(){
 const svg=$('ds');
 document.querySelectorAll('#dsViews button').forEach(b=>{b.onclick=()=>dsGo(b.dataset.v)});
 $('dsColor').onchange=()=>{dsLegend();dsFrame();saveState()};
 $('dsMin').onchange=()=>{dsPin=dsHot=null;$('dsTip').style.display='none';dsRender(dsF);saveState()};
 ['dsArrows','dsDrop'].forEach(id=>{$(id).onchange=()=>{dsFrame();saveState()}});
 $('dsSpin').disabled=dsReduce.matches;if(dsReduce.matches)$('dsSpin').closest('label').title='Off because the system asks for reduced motion';
 $('dsSpin').onchange=()=>dsSpin($('dsSpin').checked);
 document.querySelectorAll('.dsdl button').forEach(b=>{b.onclick=()=>dsExport(b.dataset.f)});
 svg.addEventListener('pointerdown',ev=>{if(ev.button!==0)return;dsDrag={x:ev.clientX,y:ev.clientY,yaw:dsYaw,pitch:dsPitch,id:ev.pointerId,on:false}});
 svg.addEventListener('pointermove',ev=>{
  if(dsDrag&&(ev.buttons&1)){const dx=ev.clientX-dsDrag.x,dy=ev.clientY-dsDrag.y;
   if(!dsDrag.on&&Math.hypot(dx,dy)>4){dsDrag.on=true;try{svg.setPointerCapture(dsDrag.id)}catch(e){}dsSpin(false);cancelAnimationFrame(dsAnim);
    dsPin=dsHot=null;$('dsTip').style.display='none';dsSetView(null);svg.classList.add('grabbing')}
   if(dsDrag.on){dsYaw=dsDrag.yaw+dx*.009;dsPitch=Math.max(-Math.PI/2,Math.min(Math.PI/2,dsDrag.pitch+dy*.009));dsFrame()}return}
  if(dsPin)return;const p=dsNearest(ev);svg.style.cursor=p?'pointer':'';
  if((p?.d||null)!==dsHot){dsHot=p?.d||null;dsFrame();if(dsHot)dsTipShow(dsHot,false);else $('dsTip').style.display='none'}});
 svg.addEventListener('pointerup',ev=>{const d=dsDrag;dsDrag=null;svg.classList.remove('grabbing');if(!d)return;if(d.on){saveState();return}
  const p=dsNearest(ev);if(p)dsPinTo(p.d);else if(dsPin)dsUnpin()});
 svg.addEventListener('pointercancel',()=>{dsDrag=null;svg.classList.remove('grabbing')});
 svg.addEventListener('pointerleave',()=>{if(!dsPin&&!dsDrag&&dsHot){dsHot=null;$('dsTip').style.display='none';dsFrame()}});
 svg.addEventListener('dblclick',()=>dsGo('3d'));
 svg.addEventListener('keydown',ev=>{const st={ArrowLeft:[-.12,0],ArrowRight:[.12,0],ArrowUp:[0,-.12],ArrowDown:[0,.12]}[ev.key];
  if(ev.key==='Home'){ev.preventDefault();dsGo('3d');return}if(!st)return;ev.preventDefault();dsSpin(false);dsSetView(null);
  dsYaw+=st[0];dsPitch=Math.max(-Math.PI/2,Math.min(Math.PI/2,dsPitch+st[1]));dsFrame()});
 document.addEventListener('pointerdown',e=>{if(dsPin&&!e.target.closest('.dsplot')&&!e.target.closest('#dsSide'))dsUnpin()});
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&dsPin)dsUnpin()});
 let w=svg.clientWidth;new ResizeObserver(()=>{if(svg.clientWidth!==w&&svg.clientWidth){w=svg.clientWidth;dsFrame()}}).observe(svg);
 if('IntersectionObserver' in window)new IntersectionObserver(es=>{dsSeen=es[0].isIntersecting}).observe(svg);
}
