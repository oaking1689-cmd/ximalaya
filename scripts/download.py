#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
喜马拉雅播客下载器
用法: python download.py <播客主页URL> [--date YYYY-MM-DD] [--output DIR]
依赖: yt-dlp, ffmpeg (需在系统PATH或同目录ffmpeg/bin/下)
"""
import os, sys, subprocess, json, re
from pathlib import Path

def find_ffmpeg():
    candidates = [
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "douyin-recorder", "DouyinLiveRecorder_v4.0.7", "ffmpeg", "bin", "ffmpeg.exe"),
        r"C:\Users\happy\.qclaw\tools\douyin-recorder\DouyinLiveRecorder_v4.0.7\ffmpeg\bin\ffmpeg.exe",
        "ffmpeg"
    ]
    for c in candidates:
        if os.path.isfile(c) or c == "ffmpeg":
            return c
    return None

def get_album_id(url):
    """从播客主页URL提取专辑ID"""
    # https://www.ximalaya.com/revoice/tags/xx -> revoice/tags/xx
    # https://www.ximalaya.com/renrou/78234632 -> renrou/78234632
    m = re.search(r'ximalaya\.com/([^/]+/\d+)', url)
    if m:
        return m.group(1)
    # 尝试直接搜索播客名称
    name = re.search(r'ximalaya\.com/[^/]+/(\d+)', url)
    if name:
        return name.group(1)
    # 如果是关键词搜索URL
    if 'search' in url or 'tags' in url:
        keyword = re.search(r'keyword=([^&]+)', url)
        if keyword:
            return f"search:{keyword.group(1)}"
    return None

def download_podcast(url, output_dir=None, date=None, cookies=None):
    """
    下载喜马拉雅播客音频
    
    Args:
        url: 播客主页URL
        output_dir: 输出目录，默认 ~/.qclaw/workspace/ximalaya-audio/
        date: 可选，筛选特定日期的音频
        cookies: 可选，cookies文件路径用于认证
    
    Returns:
        list: 下载成功的音频文件路径
    """
    if output_dir is None:
        output_dir = os.path.join(os.path.expanduser("~"), ".qclaw", "workspace", "ximalaya-audio")
    os.makedirs(output_dir, exist_ok=True)
    
    # 检查 yt-dlp
    ytdlp = None
    for p in ["yt-dlp", "yt-dlp.exe",
              os.path.join(os.path.dirname(os.path.abspath(__file__)), "yt-dlp.exe"),
              r"C:\Users\happy\AppData\Roaming\QClaw\npm-global\node_modules\yt-dlp\yt-dlp.exe"]:
        if os.path.isfile(p) or p == "yt-dlp" or p == "yt-dlp.exe":
            ytdlp = p; break
    
    if not ytdlp or not os.path.isfile(ytdlp) and ytdlp not in ("yt-dlp", "yt-dlp.exe"):
        # 尝试从 npm 安装路径
        candidate = r"C:\Users\happy\AppData\Roaming\QClaw\npm-global\node_modules\yt-dlp\yt-dlp.exe"
        if os.path.isfile(candidate):
            ytdlp = candidate
    
    ffmpeg_path = find_ffmpeg()
    
    extra_args = []
    if cookies:
        extra_args += ["--cookies", cookies]
    if ffmpeg_path and os.path.isfile(ffmpeg_path):
        extra_args += ["--ffmpeg", ffmpeg_path]
    
    cmd = [ytdlp, "--version"]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        print(f"yt-dlp version: {r.stdout.strip()}")
    except:
        print("ERROR: yt-dlp not found. Install with: pip install yt-dlp")
        return []
    
    # 尝试下载专辑所有音频
    cmd = [
        ytdlp,
        "--flat-playlist",        # 不下载专辑封面等内容，只下载音频
        "-f", "bestaudio/best",
        "--audio-format", "mp3",
        "--audio-quality", "5",
        "-o", os.path.join(output_dir, "%(album)s", "%(title)s.%(ext)s"),
        "--extract-audio",
    ] + extra_args + [url]
    
    print(f"Running: {' '.join(cmd[:5])} ... {url}")
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=300)
        print("STDOUT:", result.stdout[-1000:] if result.stdout else "")
        if result.returncode != 0:
            print("STDERR:", result.stderr[-1000:] if result.stderr else "")
    except subprocess.TimeoutExpired:
        print("ERROR: Download timed out after 5 minutes")
        return []
    
    # 查找下载的文件
    files = []
    for f in Path(output_dir).rglob("*.mp3"):
        files.append(str(f))
    
    print(f"Downloaded {len(files)} files to {output_dir}")
    return files

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    url = sys.argv[1]
    output_dir = None
    date_filter = None
    cookies = None
    
    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == "--output" and i+1 < len(sys.argv):
            output_dir = sys.argv[i+1]; i += 2
        elif sys.argv[i] == "--date" and i+1 < len(sys.argv):
            date_filter = sys.argv[i+1]; i += 2
        elif sys.argv[i] == "--cookies" and i+1 < len(sys.argv):
            cookies = sys.argv[i+1]; i += 2
        else:
            i += 1
    
    files = download_podcast(url, output_dir, date_filter, cookies)
    print(f"\nResult: {len(files)} files")
    for f in files:
        print(f"  {f}")