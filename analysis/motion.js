'use strict';
const $ = id => document.getElementById(id);
const show = (id, text) => { $(id).textContent = text; };
const D = JSON.parse($('measurements').textContent);
const fps = D.captureFps, playback = D.playbackFps;
show('capture',D.width+' × '+D.height+'   /   '+fps.toLocaleString('en-US')+' FPS');
const video = $('vid'), phases = D.phases, last = D.v.length - 1;
const cycleCount = phases.length / 2;
const interval = (phases.at(-1).end - phases[0].start) / cycleCount;
const shades = {mint:'#77e8cf',blue:'#99cdff',gold:'#ffcd81',lilac:'#cebcff',dim:'#b5cad6'};
const colors = [shades.mint, shades.blue];
const positionNames = {
  head_contour:'Head contour', bill_estimate:'Estimated from bill',
  occluded:'Head obscured', frame_edge:'Outside frame or clipped'
};
const offset = D.center.map(([x,y]) => x == null || y == null ? null :
  [x-D.width/2,D.height/2-y,Math.hypot(x-D.width/2,D.height/2-y)]);
const clipped = D.center.map((_,i) => D.clip.some(([a,b]) => i>=a && i<b));
const limit = n => Math.min(last,Math.max(0,Math.round(n)));
let frame = limit(Number(location.hash.match(/^#frame=(\d+)$/)?.[1] ?? 207));
let metric = true, lengthCM = 47.5, scale, unit, speedFactor, speedUnit;
let strokes = [];
const fmt = (val, digits=1) => val == null ? '—' : val.toFixed(digits);
const signed = v => (v>0 ? '+' : '') + fmt(v);
const sizeText = (v, sign=false) => v == null ? '—' :
  (sign ? signed(v*scale) : fmt(v*scale)) + ' '+unit;
const ms = i => i*1000/fps;
const cell = (n,digits=3) => n == null ? '' : n.toFixed(digits);
const toCM = px => px == null ? null : px*lengthCM/D.reference;
const tiltText = v => v == null ? '—' : signed(v)+'°';
const tableHeader = labels => '<tr>'+labels.map(t=>'<th>'+t+'</th>').join('')+'</tr>';
const cells = values => values.map(v=>'<td>'+v+'</td>').join('');
const jump = (i,label) => '<td><button data-jump="'+i+'">'+label+'</button></td>';
const charts = ['profile','velocity','rearPlot','heightPlot','tiltPlot','centerPlot'];
const left=46, right=13;
const xAt = (w,i) => left+i*(w-left-right)/last;
const cache = new Map();

// Reuse the same bill-to-tail reference for every projected distance.
function update(){
  lengthCM = Number($('length').value);
  scale = metric ? lengthCM/D.reference : 1;
  unit = metric ? 'cm' : 'px';
  speedUnit = metric ? 'm/s' : 'px/s';
  speedFactor = scale*fps*(metric ? .01 : 1);
  const mean = i => (phases[i].sweep+phases[i+2].sweep)/2;
  const time = i => (phases[i].frames+phases[i+2].frames)/2;
  const stat = (id,v,u) => { $(id).innerHTML=v+' <i>'+u+'</i>'; };
  stat('frequency',fmt(fps/interval,2),'Hz');
  stat('timing',[0,1].map(i=>Math.round(ms(time(i)))).join(' / '),'ms');
  stat('distance',fmt(mean(0)*scale,0),unit);
  stat('speed',[0,1].map(i=>fmt(mean(i)*speedFactor/time(i),+metric)).join(' / '),speedUnit);
  show('speedTitle',(metric?'Estimated mean speed':'Mean speed')+' ('+speedUnit+')');
  $('cm').setAttribute('aria-pressed',String(metric));
  $('px').setAttribute('aria-pressed',String(!metric));
  show('scale','Assumed length of '+lengthCM+' cm over '+D.reference+' pixels gives '+fmt(10*lengthCM/D.reference,2)+' mm per pixel. At '+fps.toLocaleString('en-US')+' fps, the '+fmt((last+1)/fps,3)+' s recording plays '+fmt(fps/playback,2)+'× slower at '+playback+' fps.');
  const ref=$('species').value, range=ref==='crow'?[44,51]:[41,49];
  show('note','The first two downstrokes averaged '+fmt(mean(0))+' px. '+
    (ref==='own'?'The chosen scale gives about '+Math.round(toCM(mean(0)))+' cm.':
    'The full '+(ref==='crow'?'Rabenkrähe':'Saatkrähe')+' length range gives about '+
    range.map(v=>Math.round(mean(0)*v/D.reference)).join('–')+' cm. This range covers body size alone.'));
  show('tailSummary','The tail dips about 8° twice. Its visible height then falls from '+
    sizeText(D.tail[730][0])+' to '+sizeText(D.tail[1145][0])+
    '. Rotation can make the tail look thinner even if the feathers stay spread.');
  show('liftText','The first three downstrokes show rises of '+
    D.lifts.map(([, ,rise])=>fmt(rise*scale)).join(' / ')+' '+unit+' relative to the head.');
  $('liftJumps').innerHTML=D.lifts.map(([,peak],i)=>'<button data-jump="'+peak+'">Rise '+(i+1)+' · '+fmt(ms(peak),1)+' ms</button>').join('');
  show('centerNote','The circle tracks the head. The cross marks frame center. Positive X points right and positive Y points up. '+
    (metric?'Centimetres use the same approximate scale as the wings. ':'')+
    'Offsets include camera motion and cannot establish distance flown.');
  buildTables();
  drawGraphs();
  render();
}

function buildTables(){
  const u = ' ('+unit+')', su=' ('+speedUnit+')';
  $('midLabels').innerHTML=tableHeader(['Frame','Time (ms)','Rear'+u,'Tail height'+u,'Tilt','X offset'+u,'Y offset'+u,'Distance'+u]);
  $('midRows').innerHTML=D.midpoints.map(i=>{
    const [h,a]=D.tail[i], values=offset[i]||[null,null,null];
    return '<tr>'+jump(i,i)+cells([fmt(ms(i)),D.rear[i]==null?'—':fmt(D.rear[i]*scale),h==null?'—':fmt(h*scale),tiltText(a),
      ...values.map((v,j)=>v==null?'—':j<2?signed(v*scale):fmt(v*scale))])+'</tr>';
  }).join('');
  $('labels').innerHTML=tableHeader(['Cycle','Period (ms)','Hz','Down (ms)','Up (ms)','Down'+u,'Up'+u,'Down'+su,'Up'+su]);
  let rows='';
  strokes=[['cycle','phase','start_frame','end_frame','capture_fps','assumed_length_cm','reference_px',
    'period_ms','beat_hz','phase_ms','vertical_sweep_px','estimated_sweep_cm','estimated_mean_vertical_m_s','incomplete_cycle']];
  for(let j=0;j<cycleCount;j++){
    const a=phases[2*j], b=phases[2*j+1], t=a.frames+b.frames;
    rows+='<tr>'+jump(a.start,j+1)+cells([fmt(ms(t)),fmt(fps/t,2),fmt(ms(a.frames)),fmt(ms(b.frames))]);
    rows+=a.complete?cells([a,b].map(p=>fmt(p.sweep*scale)))+
      cells([a,b].map(p=>fmt(p.sweep*speedFactor/p.frames,metric?2:0))):
      '<td class="gold" colspan="4">Gaps · timing only</td>';
    rows+='</tr>';
    for(const p of [a,b])strokes.push([j+1,p.phase,p.start,p.end,fps,lengthCM,D.reference,cell(ms(t)),cell(fps/t,4),cell(ms(p.frames)),
      cell(p.sweep,2),cell(toCM(p.sweep)),p.complete?cell(toCM(p.sweep)*fps/100/p.frames):'',+!p.complete]);
  }
  $('cycles').innerHTML=rows;
}

function exportFrames(){
  const rows=[['frame','playback_s','capture_ms','capture_fps','assumed_length_cm','reference_px','edge_clipped',
    'upper_px','lower_px','upper_est_cm','lower_est_cm','visible_tail_height_px','visible_tail_height_est_cm','tail_tilt_deg',
    'head_x_px','head_y_px','x_right_px','y_up_px','radial_offset_px','x_right_est_cm','y_up_est_cm','radial_offset_est_cm','head_tracking','rear_above_head_px','rear_above_head_est_cm']];
  for(let i=0;i<=last;i++){
    const [hi,lo]=D.v[i]||[null,null], [h,tilt]=D.tail[i], [x,y,quality]=D.center[i];
    const distances=offset[i]||[null,null,null];
    rows.push([i,cell(i/playback,6),cell(ms(i)),fps,lengthCM,D.reference,+clipped[i],
      cell(hi),cell(lo),cell(toCM(hi)),cell(toCM(lo)),cell(h,2),cell(toCM(h)),cell(tilt,2),cell(x,2),cell(y,2),
      ...distances.map(n=>cell(n)),...distances.map(n=>cell(toCM(n))),quality,cell(D.rear[i]),cell(toCM(D.rear[i]))]);
  }
  return rows;
}
function downloadCSV(name,rows){
  const csv=rows.map(row=>row.join(',')).join('\r\n');
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));
  a.download=name+'-'+fps+'fps-'+lengthCM+'cm.csv';
  a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),2000);
}

// Cache the data traces at device resolution. Only the playhead moves during playback.
function drawGraphs(){
  for(const id of charts){
    const el=$(id),w=el.clientWidth,h=el.clientHeight,r=devicePixelRatio||1;
    const layer=document.createElement('canvas');
    layer.width=el.width=Math.round(w*r);layer.height=el.height=Math.round(h*r);
    const c=layer.getContext('2d');c.scale(r,r);
    const x=i=>xAt(w,i), bottom=h-22,top=10, mid=(bottom+top)/2;
    function line(x1,y1,x2,y2,color,width=1){
      c.beginPath();c.moveTo(x1,y1);c.lineTo(x2,y2);
      c.strokeStyle=color;c.lineWidth=width;c.stroke();
    }
    function text(s,u,v,col=shades.dim,align='center'){
      c.fillStyle=col;c.font='12px Segoe UI, sans-serif';c.textAlign=align;c.fillText(s,u,v);
    }
    const axis=(z,label,zero=false)=>{
      line(x(0),z,x(last),z,zero?'#6d8895':'#284351');
      text(label,left-7,z+4,shades.dim,'right');
    };
    for(let t=0;t<=ms(last);t+=w<650?500:250){
      const u=x(t*fps/1000);
      line(u,top,u,bottom,'#284351');text(t,u,h-5);
    }
    if(id==='profile'||id==='centerPlot'){
      for(const [a,b] of D.clip){
        c.fillStyle='#f7c8791f';c.fillRect(x(a),top,x(b)-x(a),bottom-top);
        line(x(a),top,x(b),top,shades.gold,2);
      }
    }
    function trace(value,y,color,fill=false){
      // Start a new path on each valid stretch, never join missing samples.
      let first=null;
      for(let i=0;i<=last+1;i++){
        const v=i<=last?value(i):null;
        if(v!=null){
          if(first==null){first=i;c.beginPath();c.moveTo(x(i),y(v))}
          else c.lineTo(x(i),y(v));
        }else if(first!=null){
          c.strokeStyle=color;c.lineWidth=2.1;c.stroke();
          if(fill){
            c.lineTo(x(i-1),y(0));c.lineTo(x(first),y(0));
            c.closePath();c.fillStyle=color+'1c';c.fill();
          }
          first=null;
        }
      }
    }
    if(id==='profile'||id==='centerPlot'){
      const wing=id==='profile', span=wing?210:660;
      const y=v=>mid-v*(bottom-top)/(2*span);
      const step=wing?100:300;
      for(let n=-2;n<=2;n++)axis(y(step*n),fmt(n*step*scale,metric&&lengthCM<15?1:0),!n);
      for(let j=0;j<2;j++)trace(i=>(wing?D.v[i]:offset[i])?.[j],y,colors[j],wing);
    }else if(id==='rearPlot'){
      const y=v=>bottom-(v+3)*(bottom-top)/18;
      for(const n of [0,6,12])axis(y(n),fmt(n*scale,metric?(lengthCM<10?2:1):0),!n);
      for(const [start,peak] of D.lifts){
        c.fillStyle='#ffcd8114';c.fillRect(x(start),top,x(peak)-x(start),bottom-top);
      }
      trace(i=>D.rear[i],y,shades.gold);
      for(const [,peak] of D.lifts){
        c.beginPath();c.arc(x(peak),y(D.rear[peak]),4,0,2*Math.PI);
        c.fillStyle=shades.gold;c.fill();
      }
      if(w>520)text('Rear contour unavailable',x(2190),mid,shades.dim);
    }else if(id==='heightPlot'){
      const y=v=>bottom-v*(bottom-top)/32;
      for(let n of [0,15,30])axis(y(n),fmt(n*scale,metric?(lengthCM<10?2:1):0),!n);
      trace(i=>D.tail[i][0],y,shades.gold,true);
    }else if(id==='tiltPlot'){
      const y=v=>bottom-(v+10)*(bottom-top)/14;
      for(let n of [-10,-5,0,4])axis(y(n),n+'°',!n);
      trace(i=>D.tail[i][1],y,shades.lilac);
      text(w<510?'Tilt unavailable':'Thin profile or uncertain reference',x(1770),mid+5,shades.dim);
    }else{
      const max=Math.max(...phases.filter(p=>p.complete).map(p=>p.sweep*speedFactor/p.frames))*1.1;
      axis(bottom,'0',true);text(fmt(max,metric?1:0),left-7,top+4,shades.dim,'right');
      for(const p of phases)if(p.complete){
        const s=p.sweep*speedFactor/p.frames,u=x(p.start),a=x(p.end),height=s/max*(bottom-top);
        c.fillStyle=p.phase==='down'?shades.blue:shades.mint;c.fillRect(u+1,bottom-height,a-u-2,height);
        if(a-u>(metric?23:34))text(fmt(s,+metric),(u+a)/2,bottom-height/2+4,'#102532');
      }
      text('Gaps in tracking',x(1790),mid,shades.gold);
    }
    cache.set(id,{layer,w,r,top,bottom});
  }
}
function drawCursors(){
  for(const id of charts){
    const {layer,w,r,top,bottom}=cache.get(id);
    const c=$(id).getContext('2d'),u=xAt(w,frame);
    c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,layer.width,layer.height);
    c.drawImage(layer,0,0);c.scale(r,r);
    c.fillStyle='#ffffff';c.fillRect(u-.8,top-3,1.6,bottom-top+4);
    c.beginPath();c.moveTo(u-4,top-6);c.lineTo(u+4,top-6);c.lineTo(u,top);c.fill();
  }
}

// All three image panels come from one tiled video frame.
let guides=true;
function mark(c,u,v,factor){
  const size=factor>1?1.6:1;
  c.save();
  c.strokeStyle='#09293bd9';c.lineWidth=size*1.7;c.setLineDash([5*size,4*size]);
  c.beginPath();c.moveTo(0,v);c.lineTo(u-9*size,v);c.stroke();
  c.strokeStyle='#bff7ec';c.lineWidth=size*.8;c.stroke();
  c.setLineDash([]);
  const pin=(x,y,clr,r)=>{
    c.beginPath();c.arc(x,y,r*size,0,2*Math.PI);
    c.strokeStyle='#0b1b26';c.lineWidth=size*3;c.stroke();
    c.strokeStyle=clr;c.lineWidth=size*1.5;c.stroke();
  };
  pin(u,v,shades.mint,5);
  if(D.rear[frame]!=null){
    const x=u+D.rearX[frame]*factor, y=v-D.rear[frame]*factor;
    c.strokeStyle=shades.gold;c.lineWidth=size*1.4;
    c.beginPath();c.moveTo(x,v);c.lineTo(x,y);c.stroke();
    pin(x,y,shades.gold,3);
  }
  c.restore();
}
$('guides').onclick=()=>{
  guides=!guides;$('guides').setAttribute('aria-pressed',String(guides));
  show('guides',guides?'Guides on':'Guides off');drawViews();
};
function drawViews(){
  if(video.readyState<2||video.seeking)return;
  const paint=(id,x,y)=>{
    const canvas=$(id),c=canvas.getContext('2d');
    c.drawImage(video,x,y,canvas.width,canvas.height,0,0,canvas.width,canvas.height);
    return c;
  };
  const head=paint('lockedView',0,0);
  paint('tailView',0,432);
  const zoom=$('rearView').getContext('2d');
  zoom.drawImage(video,86,172,232,78,0,0,768,258);
  if(!offset[frame]){
    zoom.fillStyle='#0b1b26cc';zoom.fillRect(0,0,768,258);
    zoom.font='26px Segoe UI, sans-serif';zoom.textAlign='center';zoom.fillStyle=shades.dim;
    zoom.fillText('Head reference unavailable',384,138);
  }else if(guides){
    mark(head,256,216,1);
    mark(zoom,170*768/232,44*258/78,768/232);
  }
  const c=paint('cameraView',512,0);
  c.save();c.translate(270,216);
  if(offset[frame]){
    const [dx,dy]=offset[frame],u=dx*540/D.width,v=-dy*432/D.height;
    c.setLineDash([5,4]);c.strokeStyle='#122e40ab';c.lineWidth=1.5;
    c.beginPath();c.moveTo(0,0);c.lineTo(u,v);c.stroke();c.setLineDash([]);
    c.beginPath();c.arc(u,v,6,0,Math.PI*2);c.strokeStyle='#0a202a';c.lineWidth=3;c.stroke();
    c.strokeStyle=clipped[frame]?shades.gold:shades.mint;c.lineWidth=1.7;c.stroke();
  }
  c.beginPath();c.moveTo(-9,0);c.lineTo(9,0);c.moveTo(0,-9);c.lineTo(0,9);
  c.lineWidth=4;c.strokeStyle='#132432';c.stroke();c.lineWidth=1.7;c.strokeStyle='white';c.stroke();c.restore();
}
function render(){
  $('seek').value=frame;
  show('stamp','Frame '+frame+' · '+fmt(ms(frame))+' ms');
  show('clock',fmt(frame/playback,2)+' s playback');
  const wing=D.v[frame], p=phases.find(s=>s.start<=frame&&frame<s.end);
  show('upper','Upper '+sizeText(wing?.[0]));show('lower','Lower '+sizeText(wing?.[1]));
  show('rearHeight',D.rear[frame]==null?'Unavailable':sizeText(D.rear[frame],true));
  show('status',!offset[frame]?'Context only':!wing?'Wing view clipped':p?
    'Cycle '+p.cycle+' · '+(p.phase==='down'?'Downstroke':'Upstroke'):'Outside the six timed cycles');
  const [h,t]=D.tail[frame];
  show('tailHeight',h==null?'Unavailable':sizeText(h)+(metric?' · '+fmt(h)+' px':''));
  show('tailTilt',t==null?'Unavailable':tiltText(t));
  const [x,y,state]=D.center[frame],v=offset[frame];
  show('rawPosition',v?'x '+fmt(x)+' · y '+fmt(y)+' px':'No head sample');
  show('quality',positionNames[state]||state);
  show('cx','X '+sizeText(v?.[0],true));show('cy','Y '+sizeText(v?.[1],true));
  show('radius','Distance '+sizeText(v?.[2]));
  Array.from($('cycles').rows).forEach((row,i)=>row.classList.toggle('current',p?.cycle===i+1));
  Array.from($('midRows').rows).forEach((row,i)=>row.classList.toggle('current',frame===D.midpoints[i]));
  drawCursors();drawViews();
}
function seek(n){
  video.pause();frame=limit(n);
  if(video.readyState>=1)video.currentTime=(frame+.05)/playback;
  render();
}
function tick(){
  if(video.paused)return;
  const i=limit(Math.floor(video.currentTime*playback));
  if(i!==frame){frame=i;render()}
  requestAnimationFrame(tick);
}
video.onplay=()=>{show('play','Pause');tick()};
video.onpause=()=>show('play','Play');
video.onended=()=>seek(last);
video.onseeked=drawViews;
video.onloadeddata=drawViews;
video.onerror=()=>show('problem','The video could not play. Try a browser with H.264 support. You can still inspect and export the measurements.');
$('play').onclick=()=>{
  if(!video.paused){video.pause();return}
  if(frame===last)seek(0);
  video.play().catch(()=>{if(video.error)video.onerror()});
};
$('seek').oninput=e=>seek(+e.target.value);
$('prev').onclick=()=>seek(frame-1);$('next').onclick=()=>seek(frame+1);
for(const id of charts){
  const el=$(id), move=e=>seek((e.clientX-el.getBoundingClientRect().left-left)/(el.clientWidth-left-right)*last);
  el.onpointerdown=e=>{el.setPointerCapture(e.pointerId);move(e)};
  el.onpointermove=e=>{if(el.hasPointerCapture(e.pointerId))move(e)};
}
document.addEventListener('click',e=>{
  if(e.target.dataset.jump!=null)seek(+e.target.dataset.jump);
});
function extreme(score){
  let best=Infinity,selected=0;
  offset.forEach((v,i)=>{if(v&&score(v)<best){best=score(v);selected=i}});
  seek(selected);
}
$('closest').onclick=()=>extreme(v=>v[2]);
$('leftmost').onclick=()=>extreme(v=>v[0]);
$('highest').onclick=()=>extreme(v=>-v[1]);
$('cm').onclick=()=>{metric=true;update()};$('px').onclick=()=>{metric=false;update()};
$('species').onchange=e=>{if(e.target.value!=='own')$('length').value=e.target.value==='rook'?45:47.5;update()};
$('length').onchange=e=>{e.target.value=Math.min(200,Math.max(1,+e.target.value||lengthCM));$('species').value='own';update()};
$('export').onclick=()=>downloadCSV('Head-relative-wings',strokes);
$('framesExport').onclick=()=>downloadCSV('Head-frames',exportFrames());
window.onresize=()=>{drawGraphs();render()};
update();
if(video.readyState>=1)seek(frame);else video.onloadedmetadata=()=>seek(frame);
