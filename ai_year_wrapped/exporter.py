"""Optional Headless Chrome PNG card exporter and ffmpeg 30s Vinyl MP4 builder."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    "google-chrome",
    "google-chrome-stable",
    "chromium",
    "chromium-browser",
]


def find_chrome() -> str:
    env_bin = os.environ.get("GOOGLE_CHROME_BIN", "").strip()
    if env_bin and Path(env_bin).is_file():
        return env_bin
    for candidate in CHROME_CANDIDATES:
        if "/" in candidate:
            if Path(candidate).is_file():
                return candidate
        else:
            found = shutil.which(candidate)
            if found:
                return found
    raise RuntimeError(
        "未找到 Chrome / Chromium，无法导出 PNG 卡片。请安装 Chrome 或通过 GOOGLE_CHROME_BIN 指定可执行文件路径。"
    )


def render_html_to_png(
    html_path: Path,
    png_path: Path,
    *,
    width: int = 1200,
    height: int = 1350,
    scale: int = 2,
) -> Path:
    chrome = find_chrome()
    png_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        chrome,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        f"--force-device-scale-factor={scale}",
        f"--window-size={width},{height}",
        f"--screenshot={png_path}",
        html_path.resolve().as_uri(),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0 or not png_path.is_file() or png_path.stat().st_size == 0:
        raise RuntimeError(f"Headless Chrome 渲染失败 ({proc.returncode}): {proc.stderr.strip()}")
    return png_path


def export_vinyl_mp4(cover_png: Path, wav_path: Path, mp4_path: Path) -> Path:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError(
            "未找到 ffmpeg，无法合成 30 秒黑胶 MP4 视频。请先安装 ffmpeg（macOS: brew install ffmpeg）。"
        )
    if not cover_png.is_file():
        raise FileNotFoundError(f"缺少黑胶封面图: {cover_png}")
    if not wav_path.is_file():
        raise FileNotFoundError(f"缺少黑胶音频文件: {wav_path}")

    mp4_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg,
        "-y",
        "-loop",
        "1",
        "-i",
        str(cover_png),
        "-i",
        str(wav_path),
        "-c:v",
        "libx264",
        "-tune",
        "stillimage",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-t",
        "30",
        "-shortest",
        str(mp4_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0 or not mp4_path.is_file() or mp4_path.stat().st_size == 0:
        raise RuntimeError(f"ffmpeg 合成 MP4 失败 ({proc.returncode}): {proc.stderr.strip()}")
    return mp4_path
