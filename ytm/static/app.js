let timer;
const TOKEN=document.querySelector('meta[name=token]').content;
async function post(url,body){
 return (await fetch(url,{method:'POST',headers:{'Content-Type':'application/json','X-Token':TOKEN},
  body:JSON.stringify(body||{})})).json();
}
function gb(b){return (b/1e9).toFixed(1).replace('.',',')+' ГБ'}
let DRIVES=[];
async function loadDrives(){
 drives.innerHTML='<small>Шукаю пристрої…</small>';
 DRIVES=await (await fetch('/drives')).json();
 if(!DRIVES.length){drives.innerHTML='<small>Нічого не знайдено. Підключи флешку чи плеєр і натисни «оновити».</small>';return false}
 drives.innerHTML=DRIVES.map(d=>{
  const mounted=d.volumes.find(v=>v.mount&&(v.fs==='msdos'||v.fs==='exfat'));
  const vols=d.volumes.length?d.volumes.map(v=>esc(v.name||'без назви')+' — '+esc(v.fs_name)+
   (v.mount?'':' (не змонтовано)')).join('; '):'немає розділів';
  return '<div class="drv"><div class="hd"><div><b>'+esc(d.name)+'</b> · '+gb(d.size)+'<br><small>'+vols+'</small>'+
   (d.usable?'':'<br><small class="warn">⚠ Магнітола чи плеєр, найімовірніше, не прочитає цей формат — відформатуй у FAT32.</small>')+
   '</div><div>'+(mounted?'<button onclick="useDrive(\''+d.disk+'\')">Записувати сюди</button> ':'')+
   '<button class="sec" onclick="fmtOpen(\''+d.disk+'\')">Форматувати…</button></div></div>'+
   '<div class="fm" id="fm_'+d.disk+'" style="display:none">'+
   '<label>Формат<br><select id="fs_'+d.disk+'"><option value="FAT32">FAT32 (рекомендовано)</option>'+
   '<option value="exFAT">exFAT</option></select></label>'+
   '<label>Назва<br><input type="text" id="lb_'+d.disk+'" value="MUSIC" maxlength="11" size="11"></label>'+
   '<button class="danger" onclick="fmtGo(\''+d.disk+'\')">Стерти й відформатувати</button>'+
   '<small>Усі дані на пристрої буде видалено. Плеєри краще форматувати в їхньому власному меню — так не зітруться службові файли.</small></div></div>';
 }).join('');
 return false;
}
function useDrive(disk){
 const d=DRIVES.find(x=>x.disk===disk);
 dir.value=d.volumes.find(v=>v.mount&&(v.fs==='msdos'||v.fs==='exfat')).mount;
}
function fmtOpen(disk){const f=document.getElementById('fm_'+disk);f.style.display=f.style.display==='none'?'flex':'none'}
async function fmtGo(disk){
 const d=DRIVES.find(x=>x.disk===disk),fs=document.getElementById('fs_'+disk).value,
  lb=document.getElementById('lb_'+disk).value;
 if(!confirm('Стерти ВСІ дані на «'+d.name+'» ('+gb(d.size)+') і відформатувати в '+fs+'?\n\nЦе не можна скасувати.'))return;
 document.querySelectorAll('.drv button').forEach(b=>b.disabled=true);
 st.textContent='Форматую «'+d.name+'»… (до хвилини)';
 const j=await post('/format',{disk:disk,fs:fs,label:lb});
 if(j.error){st.textContent=j.error}else{dir.value=j.mount;st.textContent='✅ Відформатовано: '+j.mount}
 loadDrives();
}
loadDrives();
async function loadInfo(){
 const j=await (await fetch('/info')).json();
 ver.firstChild.textContent='YTM Manager '+j.version+' · yt-dlp '+j.ytdlp+
  (j.ytdlp_update?' · завантажено оновлення yt-dlp '+j.ytdlp_update+' — перезапусти застосунок':'');
}
loadInfo();setInterval(loadInfo,60000);
async function browse(){
 const j=await (await fetch('/browse')).json();
 if(j.path)dir.value=j.path;else if(j.error)alert(j.error);
}
async function loadPl(){
 pl.innerHTML='<small>Завантажую… (може зайняти до хвилини)</small>';
 const j=await (await fetch('/playlists?browser='+encodeURIComponent(br.value))).json();
 if(j.error){pl.innerHTML='<small>'+j.error+'</small>';return}
 pl.innerHTML='<label><input type="checkbox" onclick="selAll(this.checked)"> <b>Вибрати все</b></label>'+
  j.items.map(p=>'<div class="pi"><label class="h"><input type="checkbox" class="pc" value="'+p.id+
  '" onchange="plToggle(this)"> '+esc(p.title)+'</label><a href="#" onclick="return openTr(\''+p.id+
  '\')">треки ▾</a><div class="tl" id="t_'+p.id+'" style="display:none"></div></div>').join('');
}
function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;')}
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
 t.textContent='Завантажую треки…';
 const j=await (await fetch('/tracks?id='+encodeURIComponent(pid)+'&browser='+encodeURIComponent(br.value))).json();
 if(j.error){t.textContent=j.error;return false}
 const on=document.querySelector('.pc[value="'+pid+'"]').checked;
 t.innerHTML=j.items.map(x=>'<label><input type="checkbox" class="tc" value="'+x.id+'"'+(on?' checked':'')+
  ' onchange="trChange(\''+pid+'\')"> '+esc(x.title)+'</label>').join('');
 t.dataset.loaded='1';
 return false;
}
async function start(){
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
 const body={urls:urls,only:only,dir:dir.value,fmt:fmt.value,quality:qual.value,browser:br.value,sync:sync.checked,latin:latin.checked};
 go.disabled=true;log.textContent='';bar.style.width='0';
 const j=await post('/start',body);
 if(j.error){st.textContent=j.error;go.disabled=false;return}
 curId=j.id;stopBtn.style.display='inline-block';stopBtn.disabled=false;
 timer=setInterval(()=>poll(j.id),1000);
}
let curId=null;
async function cleanup(){
 if(!confirm('Файли й папки в "'+dir.value+'" буде перейменовано латиницею, теги спрощено (обкладинка й коментар видаляються). Продовжити?'))return;
 st.textContent='Обробляю…';
 const j=await post('/cleanup',{dir:dir.value});
 st.textContent=j.error?j.error:('Оброблено файлів: '+j.done+(j.errors.length?(', помилок: '+j.errors.length):''));
 if(j.errors&&j.errors.length)log.textContent=j.errors.join('\n');
}
async function stopJob(){
 stopBtn.disabled=true;
 await post('/stop/'+curId);
 st.textContent='Зупиняю: дочекаюсь завершення поточного треку…';
}
const urls_=document.getElementById('urls');
async function poll(id){
 const j=await (await fetch('/status/'+id)).json();
 log.textContent=j.log.join('\n');log.scrollTop=log.scrollHeight;
 bar.style.width=j.percent+'%';
 st.textContent=(j.current?j.current+' — ':'')+j.done_count+' нових'+(j.finished?' · завершено ✅':'');
 if(j.finished){clearInterval(timer);go.disabled=false;stopBtn.style.display='none'}
}
