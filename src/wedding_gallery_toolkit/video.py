"""Optional video probing via ffprobe (FFmpeg). Degrades gracefully."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".avi", ".webm"}


def probe_video(path: str | Path) -> dict | None:
    """Return duration/resolution/codec, or None if ffprobe unavailable."""
    if shutil.which("ffprobe") is None:
        return None
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "quiet", "-print_format", "json",
             "-show_format", "-show_streams", str(path)],
            capture_output=True, text=True, timeout=30, check=True)
        data = json.loads(out.stdout)
    except Exception:
        return None
    stream = next((s for s in data.get("streams", [])
                   if s.get("codec_type") == "video"), {})
    return {
        "path": str(path),
        "duration_s": round(float(data.get("format", {}).get("duration", 0)), 2),
        "width": stream.get("width"), "height": stream.get("height"),
        "codec": stream.get("codec_name"),
        "fps": stream.get("avg_frame_rate"),
    }
