'use strict';
// Embedded data and video keep the report usable offline.
const $ = id => document.getElementById(id);
const video = $('vid');
const D = JSON.parse($('measurements').textContent);
const P = D.phases;
const last = D.v.length - 1;
const cycleCount = P.length / 2;
const periodFrames = (P[P.length - 1].end - P[0].start) / cycleCount;
let f=460,metric=true,F=1000,L=47.5,k=47.5/D.reference,unit='cm',csv='';
const num=(x,n=1)=>x.toFixed(n),show=(id,t)=>$(id).textContent=t;

// Recompute measurements when the viewer changes the scale or frame rate.
function update(){
 F=+$('fps').value;L=+$('length').value;k=metric?L/D.reference:1;unit=metric?'cm':'px';
 const speedUnit=metric?'m/s':'px/s',speedScale=metric?0.01:1;
 const mean=i=>(P[i].sweep+P[i+2].sweep)/2, dt=i=>(P[i].frames+P[i+2].frames)/2/F;
 const stat=(id,value,u)=>$(id).innerHTML=value+' <i>'+u+'</i>';
 stat('frequency',num(F/periodFrames,2),'Hz');stat('timing',Math.round(dt(0)*1000)+' / '+Math.round(dt(1)*1000),'ms');
 stat('distance',num(mean(0)*k,0),unit);
 stat('speed',[0,1].map(i=>num(mean(i)*k/dt(i)*speedScale,+metric)).join(' / '),speedUnit);
 show('speedTitle',(metric?'Est. ':'')+'Mean vertical speed ('+speedUnit+')');
 show('chartTitle','Vertical reach ('+unit+')');
 ['cm','px'].forEach((id,i)=>{let on=metric===!i;$(id).classList.toggle('active',on);$(id).setAttribute('aria-pressed',String(on))});
 show('scale','Assumed scale of '+L+' cm across '+D.reference+' pixels, or '+num(L*10/D.reference,2)+' mm per pixel. The size reference changes distance and speed. The capture rate changes time, frequency and speed.');
 let ref=$('species').value,range=ref==='crow'?[44,51]:[41,49];
 show('note','First two downstrokes averaged '+num(mean(0))+' px. '+(ref==='own'?'At the chosen length this gives about '+Math.round(mean(0)*L/D.reference)+' cm.':'Using the full '+(ref==='crow'?'Rabenkrähe':'Saatkrähe')+' length range gives about '+range.map(v=>Math.round(mean(0)*v/D.reference)).join('–')+' cm. This range covers body size alone.')+' Camera angle and distance add uncertainty.');
 $('labels').innerHTML='<tr>'+['Cycle','Period (ms)','Hz','Down (ms)','Up (ms)','Down ('+unit+')','Up ('+unit+')','Down ('+speedUnit+')','Up ('+speedUnit+')'].map(t=>'<th>'+t+'</th>').join('')+'</tr>';
 let rows='',lines=['cycle,phase,start_frame,end_frame,capture_fps,assumed_length_cm,reference_px,period_ms,beat_hz,phase_ms,vertical_sweep_px,estimated_sweep_cm,estimated_mean_vertical_m_s,clipped_cycle'];
 for(let j=0;j<cycleCount;j++){
  let a=P[2*j],b=P[2*j+1],t=a.frames+b.frames;
  let fields=[num(t*1000/F),num(F/t,2),num(a.frames*1000/F),num(b.frames*1000/F)];
  rows+='<tr><td><button data-f="'+a.start+'">'+(j+1)+'</button></td>'+fields.map(n=>'<td>'+n+'</td>').join('')+(a.complete?[a,b].map(p=>'<td>'+num(p.sweep*k)+'</td>').join('')+[a,b].map(p=>'<td>'+num(p.sweep*k*F*speedScale/p.frames,metric?2:0)+'</td>').join(''):'<td class="orange" colspan="4">Clipped · approximate timing</td>')+'</tr>';
  for(let p of [a,b])lines.push([j+1,p.phase,p.start,p.end,F,L,D.reference,num(t*1000/F,3),num(F/t,4),num(p.frames*1000/F,3),...(p.complete?[num(p.sweep,2),num(p.sweep*L/D.reference,2),num(p.sweep*L/D.reference*F/p.frames/100,3)]:['','','']),+!p.complete].join(','));
 }
 csv=lines.join('\r\n');$('cycles').innerHTML=rows;
 $('cycles').querySelectorAll('button').forEach(b=>b.onclick=()=>seek(+b.dataset.f));
 render();
}

// Both plots share the same timeline in original frame coordinates.
function graph(id){
 const el=$(id),w=el.clientWidth,h=el.clientHeight,r=devicePixelRatio||1;
 if(el.width!==Math.round(w*r)||el.height!==Math.round(h*r)){el.width=Math.round(w*r);el.height=Math.round(h*r)}
 const c=el.getContext('2d');c.setTransform(r,0,0,r,0,0);c.clearRect(0,0,w,h);
 const x=i=>45+i*(w-57)/last,bot=h-24,top=10,mid=(bot+top)/2,y=v=>mid-v*(bot-top)/420;
 const line=(u,v,a,b,col,width=1)=>{c.beginPath();c.moveTo(u,v);c.lineTo(a,b);c.strokeStyle=col;c.lineWidth=width;c.stroke()};
 const ink=(s,u,v,col='#b8cdd8',align='center')=>{c.fillStyle=col;c.font='12px Segoe UI, sans-serif';c.textAlign=align;c.fillText(s,u,v)};
 const mint='#77e8cf',blue='#99cdff';
 for(let t=0;t*F/1000<=last;t+=w<650?500:250){
   let u=x(t*F/1000);line(u,top,u,bot,'#284351');ink(t,u,h-6)
 }
 if(id==='profile'){
  const step=metric?Math.max(1,Math.round(98*k/5)*5):100;
  for(let v=-2;v<=2;v++){let pos=y(v*step/k);if(pos<0||pos>bot+3)continue;line(x(0),pos,x(last),pos,v?'#284351':'#69828e');ink(v*step,37,pos+4,undefined,'right')}
  for(const [a,b] of D.clip){c.fillStyle='#f7c87924';c.fillRect(x(a),top,x(b)-x(a),bot-top);line(x(a),top,x(b),top,'#f7c879',3)}
  for(let j of [0,1]){
   let col=j?blue:mint;
   for(let [a,b] of D.ok){
    c.beginPath();for(let i=a;i<b;i++)c.lineTo(x(i),y(D.v[i][j]));c.strokeStyle=col;c.lineWidth=2;c.stroke();c.lineTo(x(b-1),mid);c.lineTo(x(a),mid);c.closePath();c.fillStyle=col+'1c';c.fill();
   }
  }
 }else{
  const factor=k*F*(metric ? 0.01 : 1),vmax=Math.max(...P.map(p=>p.sweep*factor/p.frames))*1.1;
  line(x(0),bot,x(last),bot,'#69828e');ink('0',36,bot+3);ink(num(vmax,metric?1:0),38,top+4,undefined,'right');
  for(let p of P)if(p.complete){
    let s=p.sweep*factor/p.frames,u=x(p.start),a=x(p.end),height=s/vmax*(bot-top);
    c.fillStyle=p.phase==='down'?blue:mint;c.fillRect(u+1,bot-height,a-u-2,height);
    if(a-u>(metric?23:34))ink(num(s,+metric),(u+a)/2,bot-height/2+4,'#102532');
  }
  ink(w>470?'Clipped':'—',x(1493),mid,'#f7c879')
 }
 line(x(f),top,x(f),bot,'white',1.6);
}

// Match the playhead, values and current table row to the displayed frame.
function render(){
 $('seek').value=f;show('stamp','Frame '+f+'  ·  '+num(f*1000/F,1)+' ms');
 show('clock',num(f/60,2)+' s playback');
 let v=D.v[f];for(let j of [0,1])show(j?'lower':'upper',(j?'Lower  ':'Upper  ')+(v?num(v[j]*k)+' '+unit:'—'));
 let p=P.find(s=>s.start<=f&&f<s.end);
 show('status',!v?'No reliable measurement at this frame':p?'Cycle '+p.cycle+'   ·   '+(p.phase==='down'?'Downstroke':'Upstroke')+(p.complete?'':'   ·   Partial cycle'):'Outside the six timed cycles');
 Array.from($('cycles').rows).forEach((row,i)=>row.classList.toggle('current',p&&p.cycle===i+1));
 graph('profile');graph('velocity')
}
function seek(i){video.pause();f=Math.max(0,Math.min(last,Math.round(i)));video.currentTime=(f+.05)/60;render()}
$('seek').oninput=e=>seek(e.target.value);$('prev').onclick=()=>seek(f-1);$('next').onclick=()=>seek(f+1);
$('play').onclick=()=>{if(video.paused){if(f>=last)seek(0);video.play()}else video.pause()};
function tick(){if(video.paused)return;let i=Math.min(last,Math.floor(video.currentTime*60));if(i!==f){f=i;render()}requestAnimationFrame(tick)}
video.onplay=()=>{show('play','Pause');tick()};video.onpause=()=>show('play','Play');video.onended=()=>seek(last);
for(const id of ['profile','velocity']){
 const el=$(id),move=e=>seek((e.clientX-el.getBoundingClientRect().left-45)/(el.clientWidth-57)*last);
 el.onpointerdown=e=>{el.setPointerCapture(e.pointerId);move(e)};
 el.onpointermove=e=>{if(el.hasPointerCapture(e.pointerId))move(e)};
}
$('cm').onclick=()=>{metric=true;update()};$('px').onclick=()=>{metric=false;update()};
$('species').onchange=e=>{if(e.target.value!=='own')$('length').value=e.target.value==='rook'?45:47.5;update()};
$('length').onchange=e=>{e.target.value=Math.min(200,Math.max(1,+e.target.value||L));$('species').value='own';update()};
$('fps').onchange=update;window.onresize=render;
$('export').onclick=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));a.download='Wing-motion-'+F+'fps-'+L+'cm.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)};
update();if(video.readyState>=1)seek(f);else video.onloadedmetadata=()=>seek(f);
