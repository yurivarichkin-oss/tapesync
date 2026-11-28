// ── Мова: українська — ключі, англійська — переклад. Статичний HTML перекладається обходом вузлів,
//    динамічні рядки — через T('текст {0}', значення). Перемикається на льоту, без перезавантаження. ──
const EN={
 // заголовок і підписи
 '— ваші плейлисти на флешку, плеєр чи SD-карту':'— your playlists on a USB drive, player or SD card',
 'Для чого музика?':'What is the music for?',
 'Cookies з браузера':'Browser cookies','без':'none','Формат':'Format','Якість':'Quality',
 '320 kbps · максимум':'320 kbps · maximum','192 kbps · для авто ⭐':'192 kbps · for the car ⭐',
 '128 kbps · економ':'128 kbps · economy','VBR · змінний бітрейт':'VBR · variable bitrate',
 'Треків у папці':'Tracks per folder','без обмеження':'no limit','до 99':'up to 99','до 255':'up to 255','до 999':'up to 999',
 'Деякі магнітоли й плеєри бачать лише перші 99 чи 255 файлів у папці':'Some car stereos and players only see the first 99 or 255 files in a folder',
 '⚠ Не всі магнітоли й старі плеєри читають M4A. Якщо є сумнів — обирай MP3.':'⚠ Not every car stereo or old player reads M4A. If in doubt, choose MP3.',
 '📚 Завантажити список моїх плейлистів':'📚 Load my playlists',
 'Натисни кнопку вище, щоб побачити свої плейлисти.':'Press the button above to see your playlists.',
 'Додаткові посилання (необовʼязково, по одному в рядок)':'Extra links (optional, one per line)',
 'Флешки й плеєри':'Drives and players','🔄 оновити':'🔄 refresh','Шукаю пристрої…':'Looking for devices…',
 'Папка призначення':'Destination folder','Огляд…':'Browse…','📂 Finder':'📂 Finder','Відкрити папку у Finder':'Open the folder in Finder',
 'Синхронізація: видаляти з папки треки, яких вже нема у вибраних плейлистах':'Sync: remove tracks from the folder that are no longer in the selected playlists',
 'Латиниця в назвах файлів і папок + спрощені теги (для магнітол і плеєрів, що не читають кирилицю)':'Latin file and folder names + simple tags (for stereos and players that can’t read Cyrillic)',
 '🧹 Привести до латиниці файли, що вже є в папці':'🧹 Convert files already in the folder to Latin',
 'Завантажити / синхронізувати':'Download / sync',
 'Готово до роботи':'Ready','⏹ Зупинити':'⏹ Stop','Поточний трек буде дороблено':'The current track will be finished',
 'Журнал ▴':'Log ▴','Журнал ▾':'Log ▾',
 // якість
 'Максимум · найбільші файли · вище за оригінал YouTube якість не зросте':'Maximum · largest files · quality can’t exceed the YouTube original',
 'Майже як 320 · на 20% менше місця':'Almost like 320 · 20% less space',
 '🚗 Оптимально для авто · у салоні різниці з 320 не чути':'🚗 Best for the car · you won’t hear a difference from 320 in a car',
 'Економ · старі плеєри, подкасти, аудіокниги · на гарній акустиці чути різницю':'Economy · old players, podcasts, audiobooks · audible on good speakers',
 'Якість як у 320 · файли менші · для навушників і телефона':'Quality like 320 · smaller files · for headphones and phones',
 '⚠ Не для авто: магнітоли можуть неправильно показувати час, погано перемотувати або не грати VBR.':'⚠ Not for the car: stereos may show the wrong time, seek badly or not play VBR at all.',
 '{0} · ≈ {1} МБ/трек, ~{2} треків на 1 ГБ':'{0} · ≈ {1} MB/track, ~{2} tracks per 1 GB',
 '≈ {0} треків (~{1} год) у вибраній якості':'≈ {0} tracks (~{1} h) at the selected quality',
 '{0} ГБ':'{0} GB',
 // шаблони
 'Авто':'Car','Меломан':'Audiophile','Старий плеєр':'Old player','Телефон':'Phone','Власні':'Custom',
 'Латиниця в назвах':'Latin names','До 255 треків у папці':'Up to 255 tracks per folder','До 99 треків у папці':'Up to 99 tracks per folder',
 'Кирилиця й обкладинки':'Cyrillic and covers','Без обмежень':'No limits','Формат, якість і папки — вручну нижче':'Format, quality and folders — set below',
 // пристрої
 'Нічого не знайдено. Підключи флешку чи плеєр і натисни «оновити».':'Nothing found. Plug in a drive or player and press “refresh”.',
 'без назви':'untitled',' (не змонтовано)':' (not mounted)','немає розділів':'no partitions',
 '⚠ Магнітола чи плеєр, найімовірніше, не прочитає цей формат — відформатуй у FAT32.':'⚠ A car stereo or player most likely can’t read this format — format it as FAT32.',
 '💾 Вільно {0} · {1}':'💾 {0} free · {1}','Записувати сюди':'Write here','📂 Відкрити у Finder':'📂 Open in Finder',
 '⏏ Вилучити':'⏏ Eject','Форматувати…':'Format…','FAT32 (рекомендовано)':'FAT32 (recommended)','Назва':'Name',
 'Стерти й відформатувати':'Erase and format',
 'Усі дані на пристрої буде видалено. Плеєри краще форматувати в їхньому власному меню — так не зітруться службові файли.':'All data on the device will be erased. Players are best formatted from their own menu, so their system files stay intact.',
 '💾 На «{0}» вільно {1} — {2}':'💾 “{0}” has {1} free — {2}',
 'Спершу дочекайся завершення або зупини завантаження.':'Wait for the download to finish or stop it first.',
 'Вилучаю «{0}»…':'Ejecting “{0}”…','⏏ «{0}» можна виймати.':'⏏ “{0}” can be unplugged.',
 'Стерти ВСІ дані на «{0}» ({1}) і відформатувати в {2}?\n\nЦе не можна скасувати.':'Erase ALL data on “{0}” ({1}) and format it as {2}?\n\nThis can’t be undone.',
 'Форматую «{0}»… (до хвилини)':'Formatting “{0}”… (up to a minute)','✅ Відформатовано: {0}':'✅ Formatted: {0}',
 ' · завантажено оновлення yt-dlp {0} — перезапусти застосунок':' · yt-dlp update {0} downloaded — restart the app',
 // плейлисти
 'Завантажую… (може зайняти до хвилини)':'Loading… (may take up to a minute)','Вибрати все':'Select all',
 'треки ▾':'tracks ▾','Завантажую треки…':'Loading tracks…',
 // завантаження
 'Читаю плейлисти…':'Reading playlists…',
 'Файли й папки в "{0}" буде перейменовано латиницею, теги спрощено (обкладинка й коментар видаляються). Продовжити?':'Files and folders in "{0}" will be renamed to Latin and their tags simplified (cover and comment are removed). Continue?',
 'Обробляю…':'Processing…','Оброблено файлів: {0}':'Files processed: {0}',', помилок: {0}':', errors: {0}',
 '⏹ Зупиняю після поточного треку…':'⏹ Stopping after the current track…',
 '✅ Готово · ':'✅ Done · ','нових: {0}':'new: {0}',', вже було: {0}':', already there: {0}',
 '💾 Може не вистачити місця':'💾 There may not be enough space',
 'Може не вистачити місця.\n\nПотрібно ≈ {0}, вільно {1}.\nВлізе приблизно {2} з {3} треків.\n\nПочати все одно? Завантаження саме зупиниться, коли місце закінчиться.':'There may not be enough space.\n\nNeeds ≈ {0}, free {1}.\nAbout {2} of {3} tracks will fit.\n\nStart anyway? The download stops by itself when the space runs out.',
 '⏏ Вилучити «{0}»':'⏏ Eject “{0}”',
};
let LANG=localStorage.getItem('lang')||(/^(uk|ru|be)/i.test(navigator.language)?'uk':'en');
const UK=Object.fromEntries(Object.entries(EN).map(([k,v])=>[v,k]));
function T(s,...a){
 let r=LANG==='en'?(EN[s]??s):s;
 a.forEach((x,i)=>{r=r.split('{'+i+'}').join(x)});
 return r;
}
// перекладає вже намальований HTML у будь-якому напрямку: кожен рядок — або ключ, або переклад
function translateDom(root){
 const map=LANG==='en'?EN:UK;
 const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
 for(let n;(n=w.nextNode());){
  const s=n.nodeValue.trim();
  if(s&&map[s])n.nodeValue=n.nodeValue.replace(s,map[s]);
 }
 root.querySelectorAll('[title]').forEach(e=>{if(map[e.title])e.title=map[e.title]});
}
