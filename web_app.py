from flask import Flask, render_template, request, jsonify
from pathlib import Path
import os
import re
import sys

BASE = Path(__file__).parent
DEPS = BASE / "_deps"
if DEPS.exists():
    sys.path.insert(0, str(DEPS))

from yt_dlp import YoutubeDL

DOWNLOADS = BASE / "downloads"
DOWNLOADS.mkdir(exist_ok=True)
FFMPEG = BASE / "ffmpeg.exe"
FFMPEG_DIR = str(BASE)
MAX_SECONDS = 2 * 60 * 60
YOUTUBE_RE = re.compile(r"^(https?://)?(www\.)?(youtube\.com|youtu\.be)/", re.I)

app = Flask(__name__)


def extract_info(url: str):
    opts = {
        "skip_download": True,
        "ffmpeg_location": FFMPEG_DIR,
        "prefer_ffmpeg": True,
    }
    with YoutubeDL(opts) as y:
        return y.extract_info(url, download=False)


def select_format(preset: str) -> str:
    if not FFMPEG.exists():
        return "best[ext=mp4]/best"  # progressive fallback (audio+video)
    if preset == "audio":
        return "bestaudio/best"
    if preset == "mp4":
        return "bestvideo[ext=mp4][vcodec*=avc1]+bestaudio[ext=m4a]/best[ext=mp4]/best"
    if preset == "best":
        # still prefer mp4/h264+aac first for player compatibility
        return "bestvideo[ext=mp4][vcodec*=avc1]+bestaudio[ext=m4a]/best[ext=mp4]/best"
    return "bestvideo+bestaudio/best"


def download_url(url: str, preset: str):
    base = {
        "ffmpeg_location": FFMPEG_DIR,
        "outtmpl": str(DOWNLOADS / "%(title).200B [%(id)s].%(ext)s"),
        "merge_output_format": "mp4",
        "retries": 5,
        "fragment_retries": 5,
        "noprogress": False,
        "prefer_ffmpeg": True,
    }
    fmt = select_format(preset)
    if preset == "audio" and FFMPEG.exists():
        opts = {
            **base,
            "format": "bestaudio/best",
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }],
        }
    else:
        opts = {**base, "format": fmt}
    with YoutubeDL(opts) as y:
        y.download([url])


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/api/download", methods=["POST"])
def api_download():
    data = request.get_json(force=True, silent=True) or {}
    url = (data.get("url") or "").strip()
    preset = (data.get("preset") or "best").strip()
    if not url or not YOUTUBE_RE.match(url):
        return jsonify({"ok": False, "error": "Geçerli bir YouTube URL'si girin."}), 400
    try:
        info = extract_info(url)
        duration = (info or {}).get("duration") or 0
        if duration and duration > MAX_SECONDS:
            return jsonify({"ok": False, "error": "Video 2 saatten uzun."}), 400
        note = None
        if not FFMPEG.exists():
            note = "ffmpeg yok: progressive MP4 indirilecek (ses+video tek dosya, kalite sınırlı olabilir)."
        download_url(url, preset)
        title = (info or {}).get("title", "Video")
        return jsonify({"ok": True, "message": f"'{title}' indirildi.", "downloads": str(DOWNLOADS), "note": note})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


if __name__ == "__main__":
    os.environ["PATH"] = f"{FFMPEG_DIR};{os.environ.get('PATH','')}"
    port = int(os.environ.get("PORT", "5001"))
    app.run(host="0.0.0.0", port=port, debug=False)
