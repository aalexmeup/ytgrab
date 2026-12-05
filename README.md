# ytgrab

A tiny YouTube downloader with a simple window. Paste a link, pick **Video (MP4)** or **Audio (MP3)**, choose a folder, hit **Download**.

Runs on Windows, Linux and macOS. Powered by [yt-dlp](https://github.com/yt-dlp/yt-dlp), with ffmpeg bundled so best-quality video and MP3 work with no extra setup.

## Windows

**Easiest:** download `ytgrab.exe` from the [Releases](../../releases) page and double-click it. Nothing to install.

Windows may show a SmartScreen warning because the exe isn't signed. Click **More info → Run anyway**.

**From source:** install [Python](https://www.python.org/downloads/) (tick *Add to PATH*), download this repo, and double-click `run.bat`. The first run installs everything automatically.

## Linux / macOS

```sh
git clone https://github.com/aalexmeup/ytgrab
cd ytgrab
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python ytgrab.py
```

Needs Tkinter. On Arch: `sudo pacman -S tk`. On Debian/Ubuntu: `sudo apt install python3-tk`.

## If downloads stop working

YouTube changes things often. Update yt-dlp:

```sh
.venv/bin/pip install -U "yt-dlp[default]"      # Linux/macOS
.venv\Scripts\pip install -U "yt-dlp[default]"  # Windows
```

or grab the newest `ytgrab.exe` from Releases.

## Note

Only download videos you have the right to download. Respect creators and YouTube's terms.

## License

MIT
