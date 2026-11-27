# Сторонні компоненти

Код YTM Manager поширюється за ліцензією [MIT](LICENSE). Готовий застосунок (`.app` / `.dmg` з релізів) містить також сторонні програми й бібліотеки з власними ліцензіями:

| Компонент | Ліцензія | Джерело |
|---|---|---|
| Python | PSF License | https://www.python.org |
| yt-dlp | Unlicense | https://github.com/yt-dlp/yt-dlp |
| yt-dlp-ejs | Unlicense | https://github.com/yt-dlp/ejs |
| Flask, Werkzeug, Jinja2 та ін. | BSD-3-Clause | https://palletsprojects.com |
| pywebview | BSD-3-Clause | https://github.com/r0x0r/pywebview |
| PyObjC | MIT | https://github.com/ronaldoussoren/pyobjc |
| mutagen | GPL-2.0-or-later | https://github.com/quodlibet/mutagen |
| certifi | MPL-2.0 | https://github.com/certifi/python-certifi |
| FFmpeg | GPL-3.0-or-later (збірка з `--enable-gpl --enable-version3`) | https://ffmpeg.org |
| LAME, x264, x265, libvpx, dav1d, opus, SVT-AV1, libvmaf, OpenSSL, xz, mpg123 | бібліотеки FFmpeg, кожна під власною ліцензією | див. нижче |

## FFmpeg

Застосунок містить незмінені бінарні файли `ffmpeg` і `ffprobe` з [Homebrew](https://formulae.brew.sh/formula/ffmpeg) разом із бібліотеками, від яких вони залежать. Ця збірка FFmpeg ліцензована за **GNU GPL версії 3 або новішої**.

Вихідний код:
- FFmpeg: https://ffmpeg.org/download.html#releases (версія вказана у `ffmpeg -version`)
- рецепт збирання й вихідний код залежностей: https://github.com/Homebrew/homebrew-core/blob/main/Formula/f/ffmpeg.rb

На запит автор надасть копію відповідного вихідного коду — відкрийте issue в репозиторії.

FFmpeg запускається як окрема програма; код YTM Manager не є його похідною роботою.
