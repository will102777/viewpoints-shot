// The planner also runs from file://. Everything a visitor imports stays in this tab.
'use strict';
const $ = id => document.getElementById(id);
const icons = {
  down:'m6 9 6 6 6-6', left:'m15 6-6 6 6 6', right:'m9 6 6 6-6 6',
  download:'M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5',
  upload:'M12 16V4m-5 5 5-5 5 5M4 16v4h16v-4',
  plus:'M12 4v16M4 12h16', x:'M5 5l14 14M19 5 5 19',
  arrow:'M6 18 18 6M6 6h12v12',
  expand:'M4 10V4h6m4 0h6v6m0 4v6h-6m-4 0H4v-6',
  help:'M22 12A10 10 0 1 1 2 12a10 10 0 1 1 20 0M9 9a3 3 0 1 1 4 2.83Q12 12.3 12 14M12 17v.1',
  globe:'M22 12A10 10 0 1 1 2 12a10 10 0 1 1 20 0M2 12h20M12 2c-6 5-6 15 0 20 6-5 6-15 0-20',
  file:'M5 2h9l5 5v15H5zM14 2v6h5M9 12h6M9 16h6',table:'M3 4h18v16H3zM3 10h18M3 15h18M10 10v10',
  copy:'M9 9h12v12H9zM5 15H3V3h12v2',box:'m12 2 10 5v10l-10 5-10-5V7zM2 7l10 5 10-5M12 12v10',
  play:'M6 3 21 12 6 21Z',pause:'M6 4h4v16H6zM14 4h4v16h-4z'
};
function icon(el, name) {
  el.querySelector(':scope > svg')?.remove();
  const svg = document.createElementNS('http://www.w3.org/2000/svg','svg');
  svg.setAttribute('viewBox','0 0 24 24');
  svg.setAttribute('aria-hidden','true');
  const path = document.createElementNS(svg.namespaceURI,'path');
  path.setAttribute('d',icons[name]);
  path.setAttribute('fill', ['play','pause'].includes(name) ? 'currentColor' : 'none');
  path.setAttribute('stroke','currentColor');
  path.setAttribute('stroke-width','1.8');
  path.setAttribute('stroke-linecap','round');
  path.setAttribute('stroke-linejoin','round');
  svg.append(path);
  el.prepend(svg);
}
const query = new URLSearchParams(location.search);
const plans = window.examples;
const ids = ['taipei','jiufen','zhengbin','yehliu'];
const film = $('film');
let zh = query.get('lang') === 'zh';
let plan, active = -1, frame = 0, axis = 1, playing = false, origin = 0, tickId = 0;
let mode = 'final', noticeId = 0;
const t = (en,tc) => zh ? tc : en;
const local = (o,key) => (zh && o[key+'_zh']) || o[key];
const two = n => String(n).padStart(2,'0');
const total = () => plan.seconds * plan.fps;
const time = seconds => two(Math.floor(seconds / 60)) + ':' + two(Math.floor(seconds % 60));
const text = (id,value) => {$(id).textContent = value;};
const on = (id,fn) => {$(id).onclick = fn;};
const pressed = (id,b) => $(id).setAttribute('aria-pressed',String(b));
const interpolate = (a,b,f) => a.map((v,i) => v + (b[i]-v)*f);
const isTaipei = () => plan === plans[0];

function toast(message) {
  text('toast',message);
  $('toast').hidden = false;
  clearTimeout(noticeId);
  noticeId = setTimeout(() => $('toast').hidden=true, 5000);
}
function translate() {
  document.documentElement.lang = t('en','zh-Hant');
  for (const el of document.querySelectorAll('[data-en]')) {
    el.textContent = t(el.dataset.en,el.dataset.zh);
    el.title = el.textContent;
    el.setAttribute('aria-label',el.textContent);
  }
  text('lang',t('繁中','EN'));
  $('mood').placeholder = t("First light. Follow wet footprints past the shops.","第一道晨光，沿著店門外的濕腳印前進。");
  $('place').placeholder = t('Dotonbori, Osaka','大阪道頓堀');
  for (const e of document.querySelectorAll('[data-icon]')) icon(e,e.dataset.icon);
  for (const [id,name] of Object.entries({prev:t('Previous shot','上一鏡'),next:t('Next shot','下一鏡'),
    expand:t('Fullscreen','全螢幕'),seek:t('Timeline','時間軸'),places:t('Select location','選擇地點')})) {
    $(id).setAttribute('aria-label',name);
    $(id).title=name;
  }
  $('expand').hidden = !document.fullscreenEnabled;
  updatePlay();
}
function buildRail() {
  const rail = $('rail');
  rail.replaceChildren();
  rail.style.setProperty('--count',plan.shots.length);
  plan.shots.forEach((s,i) => {
    const b = document.createElement('button');
    b.className='tile';
    b.title = local(s,'name');
    b.onclick=()=>select(i);
    const preview=document.createElement('b');
    if (isTaipei()) {
      preview.style.backgroundImage='url(media/strip.jpg)';
      preview.style.backgroundSize='1000% 100%';
      preview.style.backgroundPosition=(i*100/9)+'% 50%';
    } else {
      const sketch = document.createElement('canvas');
      preview.append(sketch);
    }
    const clock = document.createElement('span');
    clock.className='clock';
    clock.textContent=time(s.start);
    const rule=document.createElement('span');
    rule.className='rule';
    preview.append(clock,rule);
    const title=document.createElement('span');
    title.textContent=local(s,'name');
    b.append(preview,title);
    rail.append(b);
  });
  thumbnails();
}
function thumbnails() {
  if (!plan || isTaipei()) return;
  $('rail').querySelectorAll('canvas').forEach((c,i)=>diagram(c,plan.shots[i],.5,1,true));
}
function menu() {
  $('list').replaceChildren();
  plans.forEach((item,i)=>{
    const button = document.createElement('button');
    button.textContent = local(item,'title');
    if (item===plan) button.setAttribute('aria-current','true');
    const count=document.createElement('small');
    count.textContent = item.seconds+'s';
    button.append(count);
    button.onclick=()=>{closeMenus();openPlan(i);$('places').focus();};
    $('list').append(button);
  });
}
function refresh() {
  text('title',local(plan,'title'));
  text('stats',plan.shots.length+t(' shots',' 鏡')+'　·　'+plan.seconds+t(' sec',' 秒')+'　·　'+plan.fps+' fps');
  $('seek').max=total()-1;
  text('total',time(plan.seconds));
  menu();
  buildRail();
  active=-1;
  updateMode();
  display(frame);
}
function openPlan(i) {
  pause();
  plan=plans[i];
  frame=0;
  mode=isTaipei()?'final':'path';
  refresh();
  if(isTaipei())setMode('final');
}
function shotDetails(i) {
  if(active>=0) {
    const last=$('rail').children[active];
    last?.removeAttribute('aria-current');
    if(last)last.querySelector('.rule').style.width='0';
  }
  active=i;
  const s=plan.shots[i];
  text('current',t('SHOT ','鏡頭 ')+two(i+1)+' / '+two(plan.shots.length));
  text('shot',local(s,'name'));
  text('note',local(s,'note'));
  $('prev').disabled=i===0;
  $('next').disabled=i===plan.shots.length-1;
  const d=s.to.map((n,j)=>n-s.from[j]);
  function value(id,n,unit){
    const small=document.createElement('small');
    small.textContent=unit;
    $(id).replaceChildren(n,small);
  }
  value('lens',String(s.lens),'mm');
  value('travel',Math.hypot(...d).toFixed(1),'m');
  value('rise',(d[2]>0?'+':'')+d[2].toFixed(1),'m');
  const b=$('rail').children[i];
  b.setAttribute('aria-current','true');
  const rail=$('rail');
  const left=b.getBoundingClientRect().left-rail.getBoundingClientRect().left;
  if(left<0 || left+b.offsetWidth>rail.clientWidth)rail.scrollLeft+=left-(rail.clientWidth-b.offsetWidth)/2;
}
function display(index) {
  frame=Math.max(0,Math.min(Math.floor(index),total()-1));
  const i=plan.shots.findIndex(s=>s.end*plan.fps>frame);
  if(i!==active)shotDetails(i);
  $('seek').value=frame;
  $('seek').style.setProperty('--pct',100*frame/(total()-1)+'%');
  text('stamp',time(frame/plan.fps)+':'+two(frame%plan.fps));
  text('frame',t('FRAME ','影格 ')+String(frame+1).padStart(String(total()).length,'0')+' / '+total());
  const s=plan.shots[i];
  const f=(frame-s.start*plan.fps)/((s.end-s.start)*plan.fps-1);
  $('rail').children[i].querySelector('.rule').style.width=(f*100)+'%';
  const u=.64*f+.36*f*f*(3-2*f);
  diagram($('minimap'),s,u,axis,false);
  if(mode==='path')diagram($('plot'),s,u,axis,true);
}
function updateMode(){
  film.hidden=mode==='path';
  $('plot').hidden=mode!=='path';
  for (const id of ['final','layout','path']){
    pressed(id,id===mode);
    $(id).hidden=!isTaipei()&&id!=='path';
  }
  text('status',mode==='path'?t('Virtual camera paths in metres. The dark view includes the aim point.','虛擬機位以公尺表示，深色視圖含瞄準點。'):
       mode==='layout'?t('Blender Workbench · generated with the included script.','由專案腳本產生的 Blender Workbench 預演。'):
       t('Blender Cycles · reference film. Switch to Layout to see the included scene.','Blender Cycles 參考成片。選「預演」查看附帶腳本建立的場景。'));
}
function setMode(next) {
  const resume=playing;
  pause();
  mode=next;
  updateMode();
  if(mode!=='path') {
    const src='media/'+(mode==='layout'?'layout':'taipei')+'.mp4';
    if(film.getAttribute('src')!==src) {
      film.removeAttribute('poster');
      film.src=src;
    }
    film.currentTime=frame/plan.fps;
  }
  display(frame);
  if(resume)play();
}
function updatePlay(){
  icon($('play'),playing?'pause':'play');
  $('play').setAttribute('aria-label',playing?t('Pause','暫停'):t('Play','播放'));
}
function pause() {
  playing=false;
  film.pause();
  cancelAnimationFrame(tickId);
  updatePlay();
}
function seek(n){
  display(n);
  if(mode!=='path')film.currentTime=frame/plan.fps;
  origin=performance.now()-1000*frame/plan.fps;
}
function select(i){if(plan.shots[i])seek(plan.shots[i].start*plan.fps);}
function tick(){
  if(!playing)return;
  const sec=mode==='path'?(performance.now()-origin)/1000:film.currentTime;
  const n=Math.floor(sec*plan.fps+.00001);
  if(n!==frame)display(n);
  if(n>=total()){pause();return;}
  tickId=requestAnimationFrame(tick);
}
function play(){
  if(frame===total()-1)seek(0);
  playing=true;
  origin=performance.now()-1000*frame/plan.fps;
  updatePlay();
  if(mode!=='path')film.play().catch(e=>{
    if(e.name!=='AbortError'){pause();toast(t('Playback unavailable. Try Path.','無法播放，請試用軌跡模式。'));}
  });
  tick();
}
function toggle(){if(playing)pause();else play();}
film.onended=()=>{if(mode!=='path'){display(total()-1);pause();}};
film.onerror=()=>{if(plan && mode!=='path'){pause();setMode('path');toast(t('Video unavailable. Showing camera paths.','無法開啟影片，切換為軌跡。'));}};
film.onloadedmetadata=()=>{if(plan&&mode!=='path'&&!playing)film.currentTime=frame/plan.fps;};
for (const id of ['final','layout','path'])on(id,()=>setMode(id));
for (const id of ['film','play','plot'])on(id,toggle);
on('expand',()=>document.fullscreenElement?document.exitFullscreen():$('screen').requestFullscreen());
on('prev',()=>select(active-1));
on('next',()=>select(active+1));
$('seek').oninput=e=>seek(+e.target.value);
for(const [id,a] of [['xy',1],['xz',2]])on(id,()=>{
  axis=a;
  pressed('xy',a===1);
  pressed('xz',a===2);
  display(frame);
});
on('lang',()=>{zh=!zh;translate();refresh();});
function closeMenus(){
  for (const [id,list] of [['places','list'],['export','files']]){
    $(list).hidden=true;
    $(id).setAttribute('aria-expanded','false');
  }
}
for (const [id,list] of [['places','list'],['export','files']])on(id,()=>{
  const show=$(list).hidden;
  closeMenus();
  if(show){$(list).hidden=false;$(id).setAttribute('aria-expanded','true');}
});
document.addEventListener('click',e=>{if(!e.target.closest('.group'))closeMenus();});
document.addEventListener('keydown',e=>{
  if(e.key==='Escape')closeMenus();
  if(e.altKey||e.metaKey||e.ctrlKey||e.target.closest('input,textarea,select,dialog')||document.querySelector('dialog[open]'))return;
  if(e.code==='Space'&&!e.target.closest('button,a')){e.preventDefault();toggle();}
  if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
    e.preventDefault();
    const inc=e.key==='ArrowRight'?1:-1;
    if(e.shiftKey)select(active+inc);else{pause();seek(frame+inc);}
  }
});
// Orthographic projection. The overview fits the target, the inset follows the camera.
function diagram(canvas,s,u,axis,dark){
  const w=canvas.clientWidth,h=canvas.clientHeight;
  if(w<1||h<1)return;
  const ratio=Math.min(devicePixelRatio||1,2);
  if(canvas.width!==Math.round(w*ratio)||canvas.height!==Math.round(h*ratio)){
    canvas.width=Math.round(w*ratio);
    canvas.height=Math.round(h*ratio);
  }
  const c=canvas.getContext('2d');
  c.setTransform(ratio,0,0,ratio,0,0);
  c.clearRect(0,0,w,h);
  const big=dark&&canvas.id==='plot';
  const padding=big?Math.min(w*.18,126):dark?16:27;
  const top=big?Math.min(h*.35,96):dark?12:49;
  const bottom=big?Math.min(h*.3,90):dark?20:18;
  const points=[s.from,s.to];
  if(dark)points.push(s.aim_from,s.aim_to);
  const bounds=i=>[Math.min(...points.map(p=>p[i])),Math.max(...points.map(p=>p[i]))];
  const [x,X]=bounds(0),[y,Y]=bounds(axis);
  const k=Math.max(.001,Math.min((w-2*padding)/Math.max(X-x,.01),(h-top-bottom)/Math.max(Y-y,.01)));
  const project=p=>[w/2+(p[0]-(X+x)/2)*k,(h+top-bottom)/2-(p[axis]-(Y+y)/2)*k];
  const a=project(s.from),b=project(s.to);
  const pos=project(interpolate(s.from,s.to,u)),target=project(interpolate(s.aim_from,s.aim_to,u));
  const accent=dark?'#ff8756':'#fa5426',ink=dark?'#dbe6de':'#353a35';
  function line(p,q,col,lw=1,dashes=[]){
    c.beginPath();
    c.setLineDash(dashes);c.moveTo(...p);c.lineTo(...q);
    c.lineWidth=lw;c.strokeStyle=col;c.stroke();c.setLineDash([]);
  }
  function dot(p,r,fill,edge,lw=1){
    c.beginPath();c.arc(...p,r,0,2*Math.PI);c.fillStyle=fill;c.fill();
    if(edge){c.strokeStyle=edge;c.lineWidth=lw;c.stroke();}
  }
  if(dark){
    c.fillStyle='#192826';c.fillRect(0,0,w,h);
    const step=big?32:13;
    for(let i=w/2%step;i<w;i+=step)line([i,0],[i,h],'#ffffff0e');
    for(let j=h/2%step;j<h;j+=step)line([0,j],[w,j],'#ffffff0e');
  }else{
    c.fillStyle='#444b431f';
    for(let i=8;i<w;i+=13)for(let j=8;j<h;j+=13)c.fillRect(i,j,1.3,1.3);
  }
  const deg=Math.atan2(target[1]-pos[1],target[0]-pos[0]);
  const half=Math.atan((axis===1?18:10.125)/s.lens);
  const radius=big?Math.min(Math.hypot(target[1]-pos[1],target[0]-pos[0]),w*.34):dark?16:47;
  c.beginPath();c.moveTo(...pos);c.arc(...pos,radius,deg-half,deg+half);c.closePath();
  c.fillStyle=dark?'#ff9f662d':'#fa62241c';c.fill();
  if(dark){
    line(project(s.aim_from),project(s.aim_to),'#87baaa',1,[3,3]);
    line(pos,target,'#cae5d999',1,[5,5]);
    dot(target,big?6:2,'#162624','#baf3de',big?2:1);
    if(big){
      c.font='12px monospace';c.fillStyle='#bddcd1';
      c.fillText(t('AIM','目標'),target[0]-10,target[1]-15);
      c.fillStyle='#fdf4e5';
      c.fillText((axis===1?'XY':'XZ')+'   /   '+s.lens+' mm   /   '+(1/k*(w*.15)).toFixed(2)+' m',18,h-78);
      line([18,h-70],[18+w*.15,h-70],'#fff8',2);
    }
  }
  line(a,b,ink,dark&&!big?1:1.65,[4,3]);
  line(a,pos,accent,big?3:2);
  for (const point of [a,b])dot(point,dark&&!big?2:4,dark?'#192826':'white',ink,1.5);
  c.save();c.translate(...pos);c.rotate(deg);
  const size=big?12:dark?4:8;
  c.scale(size,size);c.beginPath();c.moveTo(1.3,0);c.lineTo(-.8,-.76);c.lineTo(-.55,0);c.lineTo(-.8,.76);c.closePath();
  c.fillStyle=accent;c.strokeStyle=dark?'#192826':'white';c.lineWidth=1.2/size;c.stroke();c.fill();c.restore();
}
function download(data,ext,mime){
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([data],{type:mime}));
  a.download='viewpoints-shot-'+(ids[plans.indexOf(plan)]||'custom')+'.'+ext;
  a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),10000);
  closeMenus();
}
on('json',()=>download(JSON.stringify(plan,null,2)+'\n','json','application/json'));
on('csv',()=>download(ShotPlan.csv(plan,zh),'csv','text/csv;charset=utf-8'));
function importer(){
  pause();
  $('compose').close();
  text('problem','');
  $('importer').showModal();
}
on('import',importer);
on('importNext',importer);
on('filepick',()=>$('upload').click());
function parsePlan(raw) {
  if(new Blob([raw]).size>1048576)throw new Error(t('The limit is 1 MiB.','檔案上限為 1 MiB。'));
  const data=JSON.parse(raw.trim().replace(/^```(?:json)?\s*|```$/gi,''));
  plans[4]=ShotPlan.validate(data);
  $('importer').close();
  $('pasted').value='';
  openPlan(4);
  toast(t('Your plan is ready.','已載入運鏡計畫。'));
}
function failed(err){
  const msg=t('Could not import · ','無法匯入 · ')+String(err.message).slice(0,170);
  if($('importer').open)text('problem',msg);else toast(msg);
}
on('useText',()=>{try{parsePlan($('pasted').value);}catch(err){failed(err);}});
$('upload').onchange=async e=>{
  const file=e.target.files[0];
  e.target.value='';
  if(!file)return;
  try{
    if(file.size>1048576)throw new Error(t('The limit is 1 MiB.','檔案上限為 1 MiB。'));
    parsePlan(new TextDecoder('utf-8',{fatal:true}).decode(await file.arrayBuffer()));
  }catch(err){failed(err);}
};
document.querySelectorAll('.close').forEach(b=>b.onclick=()=>b.closest('dialog').close());
function edit(){
  $('ready').hidden=true;
  $('config').hidden=false;
  $('place').focus();
}
on('new',()=>{
  pause();
  edit();
  $('compose').showModal();
  $('place').focus();
});
on('back',edit);
let briefOnly=false;
for(const id of ['makeBrief','makePlan'])on(id,()=>{
  briefOnly=id==='makeBrief';
  pressed('makePlan',!briefOnly);
  pressed('makeBrief',briefOnly);
});
$('promptForm').onsubmit=e=>{
  e.preventDefault();
  const place=$('place').value.trim();
  if(!place)return;
  const seconds=+$('duration').value, fps=+$('fps').value, mood=$('mood').value.trim();
  const brief=t(
    'Write a standalone production brief for a photoreal Blender walkthrough of '+JSON.stringify(place)+'. ',
    '請為'+JSON.stringify(place)+'寫一份可以直接交付製作的 Blender 照片級寫實漫遊提示詞。'
  )+seconds+' s / 3840 × 2160 / '+fps+' fps / '+(seconds*fps)+t(' frames. ',' 格。')+mood+'\n\n'+t(
    'Check local maps, the operator’s plans and recent photos from two angles. Link evidence for the route. Separate observations, staging and unresolved details. Build the terrain, subject, streets and distant silhouettes in metres. Keep people out of the image, including reflections. Leave a local trace of someone who just left, or a natural process still settling.\n\nWrite continuous timed shots. Name the height, lens, movement, foreground reveal and sound across each cut. Move close enough to show how one place-specific detail was made, its scale, wear and contact shadow. Identify light sources, reflections and texture in the shade. Where plausible, try low light after rain. Reject repeating bright windows or clipped highlights.\n\nSpecify an unused reverse angle that could disprove the geometry, one site-specific rejection test and a first motion test. Require reviews of scale, light and camera continuity, matched before/after frames, then a packed editable .blend, final film and revision log. Return the brief alone.',
    '查當地圖面、營運單位資料與兩個角度的近期照片，附上路線依據，分開事實、導演安排及待查項目。用公尺建出地形、主角、周邊與遠景的完整真三維空間。畫面與倒影都無人，保留剛有人離開的在地痕跡或仍在變化的自然現象。\n\n寫出完整銜接的秒數、機位高度、焦段、運鏡方向、前景遮擋和跨鏡聲音。靠近一個在地構造，寫出尺度、接合、磨損和接觸陰影。交代光源、反射與暗部質感，適合時用雨後斜陽。避免窗格等距發光和大片死白。\n\n要求以一個反向機位驗證幾何，提出一項當地特有的退件標準。先交關鍵格及短試片，分工檢查比例、光線和運鏡並比較同角度前後差異。最後交付封裝的 .blend、成片與迭代紀錄。這一回合只輸出完整提示詞。');
  $('result').value=briefOnly?brief:ShotPlan.prompt({place,seconds,fps,mood,zh});
  $('importNext').hidden=briefOnly;
  text('copyHelp',briefOnly?t('Use this prompt to request a written production brief.','複製後交給助理，就能撰寫完整的製作指令。'):t('Copy the prompt. Paste the JSON reply into Import to inspect the moves.','複製提示詞，將助理回傳的 JSON 貼進「匯入」預覽路徑。'));
  $('ready').querySelector('.tag').textContent=briefOnly?t('02 / BRIEF','02 / 拍攝提示詞'):t('02 / SHOT PLAN','02 / 分鏡規劃');
  $('config').hidden=true;
  $('ready').hidden=false;
  text('copy',t('Copy prompt','複製提示詞'));
  icon($('copy'),'copy');
  $('copy').focus();
};
on('copy',async()=>{
  try {
    await navigator.clipboard.writeText($('result').value);
    text('copy',t('Copied','已複製'));
  }catch{
    $('result').focus();
    $('result').select();
    text('copy',t('Press Ctrl or Cmd + C','請按 Ctrl 或 Cmd + C'));
  }
});
function help(blender){
  pause();closeMenus();
  const root=$('manual');
  root.replaceChildren();
  const add=(tag,words)=>{const el=document.createElement(tag);el.textContent=words;root.append(el);};
  if(!blender){
    add('h2',t('From place to camera','從地點到機位'));
    add('p',t('1. Pick a location from the title. For Taipei 101, switch between the finished render, the simplified Blender layout and a plan view at the same frame.','1. 點選地點標題換景。台北 101 可以在同一格比對成片、Blender 預演與攝影機軌跡。'));
    add('p',t('2. Try New location. Copy the prompt to an assistant, paste the JSON reply into Import. Nothing is sent automatically.','2. 用「新地點」複製提示詞，交給 AI 助理，在「匯入」貼上 JSON 回覆。這裡不會自動傳送資料。'));
    add('p',t('3. Use ← and → for frames. Hold Shift to jump by shot. The orange arrow is the camera, the ring is its target. XY looks down. XZ shows elevation.','3. 左右鍵逐格移動，按住 Shift 可切換鏡頭。橘色箭頭是機位，圓環是目標。XY 是俯視，XZ 顯示高差。'));
  }
  add(blender?'h2':'h3',t('Rehearse in Blender','在 Blender 裡預演'));
  add('p',t('Download the repository. Save your JSON as plan.json in its root, then run this command there with Blender 4.5 LTS. Use a new output name.','下載整個專案，將 JSON 存為根目錄下的 plan.json，在同一目錄執行以下 Blender 4.5 LTS 指令，輸出請使用全新檔名。'));
  add('pre','blender -b --factory-startup --python-exit-code 1 -P blender/build.py -- plan.json --out walk.blend');
  add('p',t('Taipei includes proxy geometry. Other plans get a grid and aim markers. Add your own set before lighting or rendering.','台北範例含簡化場景，其他地點會產生比例格線與瞄準記號。可加入自己的模型再打光渲染。'));
  $('guide').showModal();
}
on('blender',()=>help(true));
on('help',()=>help(false));
translate();
openPlan(Math.max(0,ids.indexOf(query.get('plan'))));
if(isTaipei()&&['layout','path'].includes(query.get('view')))setMode(query.get('view'));
if(Number.isInteger(Number(query.get('shot'))))select(Number(query.get('shot'))-1);
new ResizeObserver(()=>{display(frame);thumbnails();}).observe($('detailpath'));
new ResizeObserver(()=>{if(mode==='path')display(frame);}).observe($('screen'));
