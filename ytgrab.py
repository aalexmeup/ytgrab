#!/usr/bin/env python3
"""ytgrab - a tiny YouTube downloader with a GUI.

Paste a link, pick Video (MP4) or Audio (MP3), choose a folder, hit Download.
Works on Windows, Linux and macOS. Powered by yt-dlp.
"""

import os
import queue
import shutil
import threading
from pathlib import Path

import imageio_ffmpeg
import yt_dlp

APP_NAME = "ytgrab"
FORMATS = ("Video (MP4)", "Audio (MP3)")


# ---------------------------------------------------------------- download logic

def find_ffmpeg() -> str:
    """System ffmpeg if installed, otherwise the copy bundled with imageio-ffmpeg."""
    return shutil.which("ffmpeg") or imageio_ffmpeg.get_ffmpeg_exe()


class _SilentLogger:
    """The windowed .exe has no console; errors still reach the GUI as exceptions."""
    def debug(self, msg): pass
    def info(self, msg): pass
    def warning(self, msg): pass
    def error(self, msg): pass


def build_options(kind: str, folder: str, hook=None) -> dict:
    opts = {
        "logger": _SilentLogger(),
        "outtmpl": os.path.join(folder, "%(title)s.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
        "ffmpeg_location": find_ffmpeg(),
        "progress_hooks": [hook] if hook else [],
    }
    if kind == "Audio (MP3)":
        opts["format"] = "ba/b"
        opts["postprocessors"] = [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }]
    else:  # best video + best audio, merged into one mp4
        opts["format"] = "bv*[ext=mp4]+ba[ext=m4a]/bv*+ba/b"
        opts["merge_output_format"] = "mp4"
    return opts


def download(url: str, kind: str, folder: str, hook=None) -> None:
    with yt_dlp.YoutubeDL(build_options(kind, folder, hook)) as ydl:
        ydl.download([url])


# ---------------------------------------------------------------- GUI

def run_gui() -> None:
    import tkinter as tk
    from tkinter import filedialog, ttk

    root = tk.Tk()
    root.title(APP_NAME)
    root.resizable(False, False)

    events: queue.Queue = queue.Queue()
    default_dir = Path.home() / "Downloads"
    url_var = tk.StringVar()
    kind_var = tk.StringVar(value=FORMATS[0])
    dir_var = tk.StringVar(value=str(default_dir if default_dir.is_dir() else Path.home()))
    status_var = tk.StringVar(value="Paste a YouTube link to start.")

    frm = ttk.Frame(root, padding=14)
    frm.grid()

    ttk.Label(frm, text="Link").grid(row=0, column=0, sticky="w")
    url_entry = ttk.Entry(frm, textvariable=url_var, width=52)
    url_entry.grid(row=0, column=1, columnspan=2, sticky="we", pady=4)
    url_entry.focus()

    ttk.Label(frm, text="Type").grid(row=1, column=0, sticky="w")
    ttk.Combobox(frm, textvariable=kind_var, values=FORMATS, state="readonly",
                 width=16).grid(row=1, column=1, sticky="w", pady=4)

    ttk.Label(frm, text="Save to").grid(row=2, column=0, sticky="w")
    ttk.Entry(frm, textvariable=dir_var, width=42).grid(row=2, column=1, sticky="we", pady=4)

    def pick_dir():
        d = filedialog.askdirectory(initialdir=dir_var.get())
        if d:
            dir_var.set(d)

    ttk.Button(frm, text="Browse…", command=pick_dir).grid(row=2, column=2, padx=(6, 0))

    bar = ttk.Progressbar(frm, length=420, maximum=100)
    bar.grid(row=3, column=0, columnspan=3, sticky="we", pady=(10, 4))
    ttk.Label(frm, textvariable=status_var, wraplength=420).grid(row=4, column=0, columnspan=3, sticky="w")

    btn = ttk.Button(frm, text="Download")
    btn.grid(row=5, column=0, columnspan=3, pady=(10, 0))

    # yt-dlp runs in a worker thread; it talks to the GUI only through `events`
    def hook(d):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            pct = d["downloaded_bytes"] / total * 100 if total else 0
            events.put(("progress", pct, d.get("_speed_str", "").strip()))
        elif d["status"] == "finished":
            events.put(("processing",))

    def worker(url, kind, folder):
        try:
            download(url, kind, folder, hook)
            events.put(("done", folder))
        except Exception as e:  # show any yt-dlp error in the window
            events.put(("error", str(e).replace("ERROR: ", "")))

    def start():
        url = url_var.get().strip()
        if not url:
            status_var.set("Paste a link first.")
            return
        btn.state(["disabled"])
        bar["value"] = 0
        status_var.set("Starting…")
        threading.Thread(target=worker, args=(url, kind_var.get(), dir_var.get()),
                         daemon=True).start()

    btn.configure(command=start)
    root.bind("<Return>", lambda _e: start() if btn.instate(["!disabled"]) else None)

    def poll():
        try:
            while True:
                ev = events.get_nowait()
                if ev[0] == "progress":
                    bar["value"] = ev[1]
                    status_var.set(f"Downloading… {ev[1]:.0f}%  {ev[2]}")
                elif ev[0] == "processing":
                    status_var.set("Processing…")
                elif ev[0] == "done":
                    bar["value"] = 100
                    status_var.set(f"Done! Saved to {ev[1]}")
                    url_var.set("")
                    btn.state(["!disabled"])
                elif ev[0] == "error":
                    status_var.set(f"Error: {ev[1]}")
                    btn.state(["!disabled"])
        except queue.Empty:
            pass
        root.after(100, poll)

    poll()
    root.mainloop()


if __name__ == "__main__":
    run_gui()
