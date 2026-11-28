<div align="center">

<img src="docs/icon.png" width="160" alt="TapeSync icon">

# TapeSync

**Your music on the car stereo or the player you love. In one click.**

[![Download for macOS](https://img.shields.io/badge/⬇_Download-macOS_(Apple_Silicon)-d6336c?style=for-the-badge)](https://github.com/yurivarichkin-oss/tapesync/releases/latest)

[Українською ↓](#українською)

</div>

## The problem

Some things you don't want to replace. The factory stereo that suits the car better than any tablet. The trusty MP3 player that has lived in your pocket for years. They sound great and never distract you with notifications. But they only play from a USB stick or a memory card.

Meanwhile all your music lives in streaming, in playlists you've built for years. Even with a subscription you can only listen offline inside the official app: you can't get the tracks as files to put on a USB drive. So you end up hunting for every song by hand, renaming files, and then keeping track of what was added to the playlist and what was removed. Tedious, and it gets old fast.

## The solution

**TapeSync** connects these two worlds. It takes your playlists and neatly lays them out in folders on a USB drive, player or SD card, so your favorite hardware plays your music.

Playlist changed? Press the button again: new tracks are downloaded and removed ones disappear from the drive too. Old stereos and players often choke on Cyrillic names and freeze on cover art, so TapeSync prepares the files so that even the pickiest device can read them.

No accounts, no subscriptions: open it, pick your playlists, press "Download".

> TapeSync currently works with **YouTube Music**. Spotify, Apple Music and iPod are [planned](#roadmap).

<p align="center"><img src="docs/screenshot.png" width="720" alt="TapeSync main window"></p>

## Features

- 📚 **Your library, right there.** Loads your playlists, including "Liked Music", through the browser where you're already signed in to YouTube. Take a whole playlist or tick individual tracks.
- 🚗 **One-click presets:** Car, Audiophile, Old player, Phone. Each sets the format, quality, Latin names and tracks-per-folder limit for you.
- 🔄 **Sync instead of copying again.** What's already on the drive is skipped. New tracks are downloaded, and tracks removed from the playlist can disappear from the device too.
- 🔤 **Friendly to old stereos and players.** Latin mode transliterates Cyrillic names, strips characters FAT drives dislike and simplifies tags, so the device doesn't freeze on cover art.
- 🎧 **MP3 or M4A**, 128 to 320 kbps or VBR, with hints on what's best for the car and what's best for headphones.
- 📁 **Tracks-per-folder limit** (99, 255 or 999) for stereos that only see the first files in a folder: big playlists are split into "Name", "Name_2"…
- 💾 **Sees your drives and players.** Shows size, free space and how many tracks will fit, warns if the device can't read the format, and can format it as FAT32 or exFAT. The Mac's internal disk can't be erased by accident.
- 💾 **Space check.** Before starting, warns if the drive is too small.
- ⏏ **Eject and notifications.** macOS tells you when everything is written, and you can safely eject the drive right from the window.
- ⏹ **Safe stop.** The current track finishes downloading, so no broken files are left behind.
- 🔧 **Updates itself.** YouTube changes often, so the app fetches a fresh [yt-dlp](https://github.com/yt-dlp/yt-dlp) when one comes out.
- 🌐 **English and Ukrainian**, with a switch in the top-right corner.

Works with any device the Mac sees as a regular disk: USB drives, SD cards, most MP3 players. Classic iPods aren't supported yet, because they need their own library through Finder, but they're [planned](#roadmap).

## Install

1. Download `TapeSync-…-arm64.dmg` from **[Releases](https://github.com/yurivarichkin-oss/tapesync/releases/latest)**.
2. Open the DMG and drag **TapeSync** into **Applications**.
3. Launch it.

> **First launch.** The app isn't signed with an Apple Developer certificate, so macOS warns that it can't verify the developer. Click **Done**, then open **System Settings → Privacy & Security**, scroll down and click **Open Anyway** next to TapeSync. You only need to do this once.
>
> If you're comfortable with Terminal: `xattr -dr com.apple.quarantine "/Applications/TapeSync.app"`

The first time it reads your playlists, macOS asks for access to the browser's cookies ("Safe Storage" in Keychain). Allow it: that's how the app sees your library. Cookies never leave your Mac.

**Requirements:** macOS 12 or later, a Mac with Apple Silicon (M1 or newer), a browser where you're signed in to YouTube (Chrome, Firefox, Safari, Brave or Edge).

## How to use

1. Pick a preset, for example **Car**.
2. Choose the browser where you're signed in to YouTube and press **Load my playlists**.
3. Tick playlists. To choose individual songs, expand "tracks ▾".
4. Plug in a drive or player and press **Write here**. If the device has the wrong format, you can format it right there.
5. Turn on sync if you want removed tracks to disappear from the drive.
6. Press **Download / sync** and wait. When it's done, press **⏏ Eject**.

## For developers

Python (Flask + yt-dlp), with an HTML/JS interface in a [pywebview](https://pywebview.flowrl.com/) window.

```bash
brew install python ffmpeg
python3 -m venv venv
venv/bin/pip install -r requirements.txt
venv/bin/python app.py            # in its own window
venv/bin/python app.py --browser  # in a browser, http://127.0.0.1:8765
```

Or just double-click `TapeSync.command`: it creates the environment, installs dependencies and updates yt-dlp.

**Release build** (`.app` + `.dmg` with Python, libraries and ffmpeg inside):

```bash
venv/bin/pip install -r requirements-dev.txt
./scripts/build_release.sh   # → dist/TapeSync-<version>-arm64.dmg
```

```
tapesync/
├── web.py          Flask: page and API
├── desktop.py      native window (pywebview)
├── downloader.py   yt-dlp: library, downloads, sync
├── macos.py        drives, formatting, eject (diskutil)
├── updater.py      yt-dlp auto-update in the built app
├── i18n.py         backend messages in English
├── translit.py, tags.py, storage.py, cleanup.py
└── templates/, static/  (static/i18n.js — interface translations)
```

## Roadmap

- 🎵 **Import playlists from Spotify and Apple Music.** Their audio is protected, so TapeSync will take only the track list and find the music on YouTube.
- 📟 **Classic iPods** (classic, nano, mini) without iTunes or Finder: TapeSync will write the device's library itself.
- 💡 Have an idea or found a bug? [Open an issue](https://github.com/yurivarichkin-oss/tapesync/issues).

## Notes

- The app runs only on your Mac (`127.0.0.1`) and doesn't send your data anywhere.
- Use it only for music you have the right to, and respect YouTube's terms.
- This is an unofficial project, not affiliated with YouTube or Google. YouTube is a trademark of Google LLC.

## License

[MIT](LICENSE) © 2026 yurivarichkin-oss

Provided "as is", without warranty. The built app contains third-party components under their own licenses, including FFmpeg (GPL-3.0). See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

---

## Українською

### Проблема

Є речі, які не хочеться міняти. Рідна магнітола в машині, яка пасує до салону краще за будь-який планшет. Улюблений MP3-плеєр, що роками живе в кишені й ніколи не підводить. Вони прекрасно звучать і не відволікають сповіщеннями. Але вміють грати лише з флешки чи карти пам'яті.

А вся ваша музика тим часом живе в стрімінгу, у плейлистах, які ви збирали роками. Навіть із підпискою її можна слухати офлайн лише в офіційному застосунку: скачати треки файлами й закинути на флешку не вийде. Залишається шукати кожну пісню вручну, перейменовувати, а потім ще й стежити, що додалось у плейлист і що з нього зникло. Незручно — і швидко набридає.

### Рішення

**TapeSync** з'єднує ці два світи. Він бере ваші плейлисти й акуратно розкладає їх по папках на флешці, плеєрі чи SD-карті, щоб улюблена техніка грала вашу музику.

Змінився плейлист? Натисніть ще раз: нове докачається, а видалене зникне й з флешки. Старі магнітоли й плеєри часто плутаються в кирилиці й зависають на обкладинках, тож застосунок підготує файли так, щоб їх прочитав навіть найвибагливіший пристрій.

Жодних акаунтів, підписок: відкрили, вибрали плейлисти, натиснули «Завантажити».

> Зараз TapeSync працює з **YouTube Music**. Spotify, Apple Music та iPod — [у планах](#плани).

<p align="center"><img src="docs/screenshot-uk.png" width="720" alt="Головне вікно TapeSync"></p>

### Що вміє

- 📚 **Ваша бібліотека одразу під рукою.** Підтягує ваші плейлисти, включно з «Liked Music», через браузер, де ви вже увійшли в YouTube. Можна взяти цілий плейлист або позначити окремі треки.
- 🔄 **Синхронізація замість повторного копіювання.** Те, що вже є на флешці, пропускається. Нове докачується, а видалене з плейлиста за бажанням зникає і з пристрою.
- 🚗 **Дружить зі старими магнітолами й плеєрами.** Режим латиниці переводить кириличні назви в латиницю, прибирає символи, які не люблять FAT-флешки, і спрощує теги, тож пристрій не зависає на обкладинках.
- 💾 **Бачить ваші флешки й плеєри.** Показує розмір і файлову систему, попереджає, якщо пристрій не прочитає формат, і може відформатувати його у FAT32 або exFAT. Внутрішній диск Mac випадково стерти неможливо.
- 🚗 **Шаблони в один клік:** Авто, Меломан, Старий плеєр, Телефон. Кожен сам виставляє формат, якість, латиницю й ліміт треків у папці.
- 🎧 **MP3 або M4A**, якість від 128 до 320 kbps або VBR, з підказками, що краще для авто, а що для навушників.
- 📁 **Ліміт треків у папці** (99, 255 чи 999) для магнітол, які бачать лише перші файли: великі плейлисти діляться на «Назва», «Назва_2»…
- 💾 **Перевірка місця.** До початку показує, скільки треків влізе, і попереджає, якщо флешка замала.
- ⏏ **Вилучення й сповіщення.** Коли все записано, macOS повідомить, а флешку можна безпечно вилучити просто з вікна.
- 🌐 **Українська та англійська**, перемикач у правому верхньому кутку.
- ⏹ **Безпечна зупинка.** Поточний трек докачується до кінця, тож биті файли не лишаються.
- 🔧 **Оновлюється сам.** YouTube часто щось змінює, тож застосунок сам підтягує свіжу версію [yt-dlp](https://github.com/yt-dlp/yt-dlp), коли вона виходить.

Працює з будь-яким пристроєм, який Mac бачить як звичайний диск: флешками, SD-картами, більшістю MP3-плеєрів. Класичні iPod поки не підтримуються, бо їм потрібна власна бібліотека через Finder, але це [в планах](#плани).

### Встановлення

1. Завантажте `TapeSync-…-arm64.dmg` зі сторінки **[Releases](https://github.com/yurivarichkin-oss/tapesync/releases/latest)**.
2. Відкрийте DMG і перетягніть **TapeSync** у папку **Програми**.
3. Запустіть.

> **Перший запуск.** Застосунок не підписаний сертифікатом Apple Developer, тож macOS попередить, що не може перевірити розробника. Натисніть «Готово», потім відкрийте **Системні параметри → Приватність і безпека**, прокрутіть донизу й натисніть **«Все одно відкрити»** біля TapeSync. Це потрібно зробити лише один раз.
>
> Альтернатива для тих, хто дружить з Терміналом: `xattr -dr com.apple.quarantine "/Applications/TapeSync.app"`

Під час першого читання плейлистів macOS спитає дозвіл на доступ до cookies браузера («Safe Storage» у «Зв'язці ключів»). Дозвольте: так застосунок бачить вашу бібліотеку. Cookies нікуди не передаються.

**Вимоги:** macOS 12 або новіша, Mac з Apple Silicon (M1 і новіші), браузер, у якому ви увійшли в YouTube (Chrome, Firefox, Safari, Brave чи Edge).

### Як користуватись

1. Виберіть браузер, у якому ви увійшли в YouTube, і натисніть **«Завантажити список моїх плейлистів»**.
2. Позначте плейлисти. Щоб вибрати окремі пісні, розгорніть «треки ▾».
3. Вставте флешку чи плеєр і натисніть **«Записувати сюди»**. Якщо пристрій має невідповідний формат, тут же можна його відформатувати.
4. За потреби увімкніть синхронізацію та латиницю.
5. Натисніть **«Завантажити / синхронізувати»** і зачекайте.

### Для розробників

Код — Python (Flask + yt-dlp), інтерфейс — HTML/JS у вікні [pywebview](https://pywebview.flowrl.com/).

```bash
brew install python ffmpeg
python3 -m venv venv
venv/bin/pip install -r requirements.txt
venv/bin/python app.py            # у власному вікні
venv/bin/python app.py --browser  # у браузері, http://127.0.0.1:8765
```

Або просто подвійний клік по `TapeSync.command`: він сам створить середовище, встановить залежності й оновить yt-dlp.

**Збірка релізу** (`.app` + `.dmg` з Python, бібліотеками та ffmpeg усередині):

```bash
venv/bin/pip install -r requirements-dev.txt
./scripts/build_release.sh   # → dist/TapeSync-<версія>-arm64.dmg
```

```
tapesync/
├── web.py          Flask: сторінка й API
├── desktop.py      власне вікно (pywebview)
├── downloader.py   yt-dlp: бібліотека, завантаження, синхронізація
├── macos.py        флешки, форматування (diskutil)
├── updater.py      автооновлення yt-dlp у зібраному застосунку
├── translit.py, tags.py, storage.py, cleanup.py
└── templates/, static/
```

### Плани

- 🎵 **Імпорт плейлистів зі Spotify та Apple Music.** Сам звук цих сервісів захищений, тож TapeSync забиратиме лише список треків, а музику знаходитиме на YouTube.
- 📟 **Класичні iPod** (classic, nano, mini) без iTunes і Finder: TapeSync сам записуватиме бібліотеку пристрою.
- 💡 Маєте ідею чи знайшли помилку? [Відкрийте issue](https://github.com/yurivarichkin-oss/tapesync/issues).

### Примітки

- Застосунок працює лише на вашому Mac (`127.0.0.1`) і нікуди не відправляє ваші дані.
- Використовуйте його лише для музики, на яку маєте право, з дотриманням умов YouTube.
- Проєкт неофіційний і не пов'язаний з YouTube чи Google. YouTube — торгова марка Google LLC.

### Ліцензія

[MIT](LICENSE) © 2026 yurivarichkin-oss

Програма надається «як є», без жодних гарантій. Готовий застосунок містить сторонні компоненти з власними ліцензіями, зокрема FFmpeg (GPL-3.0). Деталі — у [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
