let timer;
const TOKEN=document.querySelector('meta[name=token]').content;
async function get(url){return (await fetch(url,{headers:{'X-Lang':LANG}})).json()}
async function post(url,body){
 return (await fetch(url,{method:'POST',headers:{'Content-Type':'application/json','X-Token':TOKEN,'X-Lang':LANG},
  body:JSON.stringify(body||{})})).json();
}
function gb(b){return T('{0} ГБ',num((b/1e9).toFixed(1)))}
function num(s){return LANG==='en'?s:s.replace('.',',')}
function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;')}
function jsq(s){return esc(s).replace(/\\/g,'\\\\').replace(/'/g,"\\'").replace(/"/g,'&quot;')}
function n0(x){return Math.round(x).toLocaleString(LANG==='en'?'en-US':'uk-UA')}

// ── Якість: короткі тези й попередження; kbps — середній бітрейт для оцінки розміру ──
const QUAL={
 '320':{kbps:320,hint:'Максимум · найбільші файли · вище за оригінал YouTube якість не зросте'},
 '256':{kbps:256,hint:'Майже як 320 · на 20% менше місця'},
 '192':{kbps:192,hint:'🚗 Оптимально для авто · у салоні різниці з 320 не чути'},
 '128':{kbps:128,hint:'Економ · старі плеєри, подкасти, аудіокниги · на гарній акустиці чути різницю'},
 '0':{kbps:245,hint:'Якість як у 320 · файли менші · для навушників і телефона',
  warn:'⚠ Не для авто: магнітоли можуть неправильно показувати час, погано перемотувати або не грати VBR.'},
};
const TRACK_SEC=210; // середній трек ~3,5 хв
function trackMB(){return QUAL[qual.value].kbps*TRACK_SEC/8/1000}
function fitText(free){
 const tracks=free/1e6/trackMB();
 return T('≈ {0} треків (~{1} год) у вибраній якості',n0(tracks),n0(tracks*TRACK_SEC/3600));
}

// ── Шаблони: один клік виставляє формат, якість, латиницю й ліміт треків у папці ──
const PROFILES=[
 {id:'car',icon:'🚗',name:'Авто',set:{fmt:'mp3',q:'192',latin:true,pf:'255'},
  pts:['MP3 · 192 kbps','Латиниця в назвах','До 255 треків у папці']},
 {id:'hifi',icon:'🎧',name:'Меломан',set:{fmt:'mp3',q:'320',latin:false,pf:'0'},
  pts:['MP3 · 320 kbps','Кирилиця й обкладинки','Без обмежень']},
 {id:'old',icon:'📻',name:'Старий плеєр',set:{fmt:'mp3',q:'128',latin:true,pf:'99'},
  pts:['MP3 · 128 kbps','Латиниця в назвах','До 99 треків у папці']},
 {id:'phone',icon:'📱',name:'Телефон',set:{fmt:'mp3',q:'0',latin:false,pf:'0'},
  pts:['MP3 · VBR','Кирилиця й обкладинки','Без обмежень']},
 {id:'custom',icon:'⚙️',name:'Власні',pts:['Формат, якість і папки — вручну нижче']},
];
function renderProfiles(){
 prof.innerHTML=PROFILES.map(p=>'<label class="q"><input type="radio" name="prof" value="'+p.id+
  '" onchange="applyProfile(this.value)"><b>'+p.icon+' '+T(p.name)+'</b><ul>'+
  p.pts.map(x=>'<li>'+T(x)+'</li>').join('')+'</ul></label>').join('');
}
function applyProfile(id){
 const p=PROFILES.find(x=>x.id===id);
 if(p.set){fmt.value=p.set.fmt;qual.value=p.set.q;latin.checked=p.set.latin;pf.value=p.set.pf}
 settingsChanged();
}
function detectProfile(){
 const p=PROFILES.find(p=>p.set&&p.set.fmt===fmt.value&&p.set.q===qual.value&&
  p.set.latin===latin.checked&&p.set.pf===pf.value)||PROFILES.find(p=>p.id==='custom');
 document.querySelector('input[name=prof][value='+p.id+']').checked=true;
}
const SETTINGS=['fmt','qual','pf'];
function settingsChanged(){
 SETTINGS.forEach(k=>localStorage.setItem(k,window[k].value));
 localStorage.setItem('latin',latin.checked?'1':'0');
 const q=QUAL[qual.value];
 qhint.textContent=T('{0} · ≈ {1} МБ/трек, ~{2} треків на 1 ГБ',T(q.hint),num(trackMB().toFixed(1)),n0(1000/trackMB()));
 qwarn.hidden=!q.warn;qwarn.textContent=q.warn?T(q.warn):'';
 fmtwarn.hidden=fmt.value!=='m4a';
 detectProfile();
 if(DRIVES.length)loadDrivesView();else updFit();
}
function loadSettings(){
 SETTINGS.forEach(k=>{const v=localStorage.getItem(k);
  if(v!==null&&[...window[k].options].some(o=>o.value===v))window[k].value=v});
 const l=localStorage.getItem('latin');if(l!==null)latin.checked=l==='1';
 if(localStorage.getItem('qual')===null)applyProfile('car');else settingsChanged();
}

// ── Флешки й плеєри ──
let DRIVES=[];
function mountedVol(d){return d.volumes.find(v=>v.mount&&(v.fs==='msdos'||v.fs==='exfat'))}
async function loadDrives(){
 drives.innerHTML='<small>'+T('Шукаю пристрої…')+'</small>';
 DRIVES=await get('/drives');
 return loadDrivesView();
}
function loadDrivesView(){
 if(!DRIVES.length){
  drives.innerHTML='<small>'+T('Нічого не знайдено. Підключи флешку чи плеєр і натисни «оновити».')+'</small>';
  updFit();return false}
 drives.innerHTML=DRIVES.map(d=>{
  const m=mountedVol(d);
  const vols=d.volumes.length?d.volumes.map(v=>esc(v.name||T('без назви'))+' — '+esc(v.fs_name)+
   (v.mount?'':T(' (не змонтовано)'))).join('; '):T('немає розділів');
  return '<div class="drv"><div class="hd"><div><b>'+esc(d.name)+'</b> · '+gb(d.size)+'<br><small>'+vols+'</small>'+
   (d.usable?'':'<br><small class="warn">'+T('⚠ Магнітола чи плеєр, найімовірніше, не прочитає цей формат — відформатуй у FAT32.')+'</small>')+
   (m?'<br><small>'+T('💾 Вільно {0} · {1}',gb(m.free),fitText(m.free))+'</small>':'')+
   '</div><div class="btns">'+(m?'<button onclick="useDrive(\''+d.disk+'\')">'+T('Записувати сюди')+'</button>'+
   '<button class="sec" onclick="reveal(\''+jsq(m.mount)+'\')">'+T('📂 Відкрити у Finder')+'</button>':'')+
   '<button class="sec" onclick="eject(\''+d.disk+'\')">'+T('⏏ Вилучити')+'</button>'+
   '<button class="sec" onclick="fmtOpen(\''+d.disk+'\')">'+T('Форматувати…')+'</button></div></div>'+
   '<div class="fm" id="fm_'+d.disk+'" style="display:none">'+
   '<label>'+T('Формат')+'<br><select id="fs_'+d.disk+'"><option value="FAT32">'+T('FAT32 (рекомендовано)')+'</option>'+
   '<option value="exFAT">exFAT</option></select></label>'+
   '<label>'+T('Назва')+'<br><input type="text" id="lb_'+d.disk+'" value="MUSIC" maxlength="11" size="11"></label>'+
   '<button class="danger" onclick="fmtGo(\''+d.disk+'\')">'+T('Стерти й відформатувати')+'</button>'+
   '<small>'+T('Усі дані на пристрої буде видалено. Плеєри краще форматувати в їхньому власному меню — так не зітруться службові файли.')+'</small></div></div>';
 }).join('');
 updFit();
 return false;
}
function driveOfDir(){
 for(const d of DRIVES)for(const v of d.volumes)
  if(v.mount&&(dir.value===v.mount||dir.value.startsWith(v.mount+'/')))return {d:d,v:v};
 return null;
}
function updFit(){
 const x=driveOfDir();
 fit.innerHTML=x?'<small>'+T('💾 На «{0}» вільно {1} — {2}',esc(x.v.name||x.v.mount),gb(x.v.free),fitText(x.v.free))+'</small>':'';
}
function useDrive(disk){
 dir.value=mountedVol(DRIVES.find(x=>x.disk===disk)).mount;
 updFit();
}
async function reveal(path){
 const j=await post('/reveal',{path:path});
 if(j.error)st.textContent=j.error;
}
async function eject(disk){
 const d=DRIVES.find(x=>x.disk===disk);
 if(running){st.textContent=T('Спершу дочекайся завершення або зупини завантаження.');return}
 st.textContent=T('Вилучаю «{0}»…',d?d.name:disk);
 const j=await post('/eject',{disk:disk});
 st.textContent=j.error?j.error:T('⏏ «{0}» можна виймати.',d?d.name:disk);
 loadDrives();
}
function fmtOpen(disk){const f=document.getElementById('fm_'+disk);f.style.display=f.style.display==='none'?'flex':'none'}
async function fmtGo(disk){
 const d=DRIVES.find(x=>x.disk===disk),fs=document.getElementById('fs_'+disk).value,
  lb=document.getElementById('lb_'+disk).value;
 if(!confirm(T('Стерти ВСІ дані на «{0}» ({1}) і відформатувати в {2}?\n\nЦе не можна скасувати.',d.name,gb(d.size),fs)))return;
 document.querySelectorAll('.drv button').forEach(b=>b.disabled=true);
 st.textContent=T('Форматую «{0}»… (до хвилини)',d.name);
 const j=await post('/format',{disk:disk,fs:fs,label:lb});
 if(j.error){st.textContent=j.error}else{dir.value=j.mount;st.textContent=T('✅ Відформатовано: {0}',j.mount)}
 loadDrives();
}

async function loadInfo(){
 const j=await get('/info');
 ver.firstChild.textContent='TapeSync '+j.version+' · yt-dlp '+j.ytdlp+
  (j.ytdlp_update?T(' · завантажено оновлення yt-dlp {0} — перезапусти застосунок',j.ytdlp_update):'');
}
async function browse(){
 const j=await get('/browse');
 if(j.path){dir.value=j.path;updFit()}else if(j.error)alert(j.error);
}

// ── Плейлисти й треки ──
async function loadPl(){
 pl.innerHTML='<small>'+T('Завантажую… (може зайняти до хвилини)')+'</small>';
 const j=await get('/playlists?browser='+encodeURIComponent(br.value));
 if(j.error){pl.innerHTML='<small>'+j.error+'</small>';return}
 pl.innerHTML='<label><input type="checkbox" onclick="selAll(this.checked)"> <b>'+T('Вибрати все')+'</b></label>'+
  j.items.map(p=>'<div class="pi"><label class="h"><input type="checkbox" class="pc" value="'+p.id+
  '" onchange="plToggle(this)"> '+esc(p.title)+'</label><a href="#" onclick="return openTr(\''+p.id+
  '\')">'+T('треки ▾')+'</a><div class="tl" id="t_'+p.id+'" style="display:none"></div></div>').join('');
}
function selAll(x){document.querySelectorAll('.pc').forEach(c=>{c.checked=x;plToggle(c)})}
function plToggle(c){
 const t=document.getElementById('t_'+c.value);
 if(t&&t.dataset.loaded)t.querySelectorAll('.tc').forEach(x=>x.checked=c.checked);
}
function trChange(pid){
 const t=document.getElementById('t_'+pid),cs=[...t.querySelectorAll('.tc')];
 document.querySelector('.pc[value="'+pid+'"]').checked=cs.some(x=>x.checked);
}
async function openTr(pid){
 const t=document.getElementById('t_'+pid);
 if(t.style.display!=='none'){t.style.display='none';return false}
 t.style.display='block';
 if(t.dataset.loaded)return false;
 t.textContent=T('Завантажую треки…');
 const j=await get('/tracks?id='+encodeURIComponent(pid)+'&browser='+encodeURIComponent(br.value));
 if(j.error){t.textContent=j.error;return false}
 const on=document.querySelector('.pc[value="'+pid+'"]').checked;
 t.innerHTML=j.items.map(x=>'<label><input type="checkbox" class="tc" value="'+x.id+'"'+(on?' checked':'')+
  ' onchange="trChange(\''+pid+'\')"> '+esc(x.title)+'</label>').join('');
 t.dataset.loaded='1';
 return false;
}

// ── Завантаження ──
function setErrs(n){errs.hidden=!n;const t=n%10,h=n%100;errs.textContent='⚠ '+n+(LANG==='en'?(n===1?' error':' errors'):
  t===1&&h!==11?' помилка':t>=2&&t<=4&&(h<12||h>14)?' помилки':' помилок')}
function toggleLog(open){log.hidden=open===true?false:!log.hidden;logBtn.textContent=T(log.hidden?'Журнал ▴':'Журнал ▾');if(!log.hidden)log.scrollTop=log.scrollHeight;return false}
let curId=null,running=false,lastBody=null;
function collect(){
 const only={},ids=[];
 document.querySelectorAll('.pc:checked').forEach(c=>{
  ids.push('https://www.youtube.com/playlist?list='+c.value);
  const t=document.getElementById('t_'+c.value);
  if(t&&t.dataset.loaded){
   const all=[...t.querySelectorAll('.tc')],on=all.filter(x=>x.checked);
   if(on.length&&on.length<all.length)only[c.value]=on.map(x=>x.value);
  }
 });
 const urls=ids.concat(urls_.value.split('\n')).filter(x=>x.trim());
 return {urls:urls,only:only,dir:dir.value,fmt:fmt.value,quality:qual.value,per_folder:pf.value,
  browser:br.value,sync:sync.checked,latin:latin.checked};
}
async function start(force){
 const body=force&&lastBody?{...lastBody,force:true}:collect();
 lastBody=body;
 go.disabled=true;running=true;log.textContent='';bar.style.width='0';done.innerHTML='';setErrs(0);
 st.textContent=T('Читаю плейлисти…');
 const j=await post('/start',body);
 if(j.error){st.textContent=j.error;go.disabled=false;running=false;return}
 curId=j.id;stopBtn.hidden=false;stopBtn.disabled=false;
 timer=setInterval(()=>poll(j.id),1000);
}
async function cleanup(){
 if(!confirm(T('Файли й папки в "{0}" буде перейменовано латиницею, теги спрощено (обкладинка й коментар видаляються). Продовжити?',dir.value)))return;
 st.textContent=T('Обробляю…');
 const j=await post('/cleanup',{dir:dir.value});
 st.textContent=j.error?j.error:(T('Оброблено файлів: {0}',j.done)+(j.errors.length?T(', помилок: {0}',j.errors.length):''));
 if(j.errors&&j.errors.length){log.textContent=j.errors.join('\n');setErrs(j.errors.length)}
}
async function stopJob(){
 stopBtn.disabled=true;
 await post('/stop/'+curId);
 st.textContent=T('⏹ Зупиняю після поточного треку…');
}
const urls_=document.getElementById('urls');
async function poll(id){
 const j=await get('/status/'+id);
 log.textContent=j.log.join('\n');log.scrollTop=log.scrollHeight;
 setErrs(j.log.filter(x=>x.startsWith('✗')||x.startsWith('⚠ не скачано')||x.startsWith('⚠ not downloaded')).length);
 const overall=j.total?((Math.max(j.n,1)-1)+j.percent/100)/j.total*100:0;
 bar.style.width=(j.finished?100:overall)+'%';
 if(!j.finished){
  st.textContent=j.n?'⬇ '+j.n+'/'+j.total+' · '+j.current:(stopBtn.disabled?st.textContent:T('Читаю плейлисти…'));
  st.title=j.current||'';
  return;
 }
 clearInterval(timer);go.disabled=false;running=false;stopBtn.hidden=true;
 const last=j.log[j.log.length-1]||'';
 st.textContent=(last.startsWith('💾')||last.startsWith('⏹')?last.split('.')[0]+' · ':T('✅ Готово · '))+
  T('нових: {0}',j.done_count)+(j.skipped?T(', вже було: {0}',j.skipped):'');
 if(j.space){
  st.textContent=T('💾 Може не вистачити місця');
  if(confirm(T('Може не вистачити місця.\n\nПотрібно ≈ {0}, вільно {1}.\nВлізе приблизно {2} з {3} треків.\n\nПочати все одно? Завантаження саме зупиниться, коли місце закінчиться.',
   gb(j.space.need),gb(j.space.free),n0(j.space.fits),n0(j.space.count))))start(true);
  return;
 }
 await loadDrives();
 const x=driveOfDir();
 if(x)done.innerHTML='<button class="sec" onclick="reveal(\''+jsq(dir.value)+'\')">'+T('📂 Відкрити у Finder')+'</button>'+
  '<button onclick="eject(\''+x.d.disk+'\')">'+T('⏏ Вилучити «{0}»',esc(x.v.name||x.d.name))+'</button>';
}

// ── Перемикач мови ──
function setLang(l){
 LANG=l;localStorage.setItem('lang',l);
 document.documentElement.lang=l;
 document.querySelectorAll('#lang button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.l===l));
 translateDom(document.body);
 const on=document.querySelector('input[name=prof]:checked');
 renderProfiles();if(on)document.querySelector('input[name=prof][value='+on.value+']').checked=true;
 settingsChanged();loadInfo();
 if(running)setErrs(errs.hidden?0:parseInt(errs.textContent.slice(2)));
}
document.querySelectorAll('#lang button').forEach(b=>b.onclick=()=>setLang(b.dataset.l));

renderProfiles();
if(LANG!=='uk')setLang(LANG);else document.querySelectorAll('#lang button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.l==='uk'));
loadSettings();
loadDrives();
loadInfo();setInterval(loadInfo,60000);
