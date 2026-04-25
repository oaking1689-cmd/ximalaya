#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
喜马拉雅播客转写器
用法: python transcribe.py [--input DIR] [--model base|small|medium]
依赖: openai-whisper (pip install openai-whisper)
"""
import os, sys, subprocess, json
from pathlib import Path

# Whisper 模型大小: tiny, base, small, medium, large-v3
DEFAULT_MODEL = "small"

def get_audio_files(input_dir):
    """获取目录下所有音频文件"""
    audio_exts = [".mp3", ".m4a", ".wav", ".flac", ".aac", ".ogg"]
    files = []
    for f in Path(input_dir).rglob("*"):
        if f.suffix.lower() in audio_exts and f.stat().st_size > 50000:
            files.append(f)
    return sorted(files)

def transcribe_file(audio_path, model="small", language="zh"):
    """转写单个音频文件"""
    output_path = audio_path.with_suffix(".txt")
    if output_path.exists():
        print(f"  ⏭️  已存在: {output_path.name}")
        return output_path
    
    cmd = [
        sys.executable, "-m", "whisper",
        str(audio_path),
        "--model", model,
        "--language", language,
        "--output-txt",
        "--output-dir", str(audio_path.parent),
        "--fp16", "False",
    ]
    
    print(f"  🎤 转写: {audio_path.name} (model={model})")
    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=600)
    
    if result.returncode != 0:
        print(f"  ❌ 错误: {result.stderr[-500:]}")
        return None
    
    print(f"  ✅ 完成: {output_path.name}")
    return output_path

def transcribe_all(input_dir, model=None, language="zh"):
    """转写目录下所有音频文件"""
    if model is None:
        model = DEFAULT_MODEL
    
    if not os.path.isdir(input_dir):
        print(f"ERROR: 目录不存在: {input_dir}")
        return []
    
    files = get_audio_files(input_dir)
    if not files:
        print(f"WARNING: 目录下没有找到音频文件: {input_dir}")
        return []
    
    print(f"找到 {len(files)} 个音频文件")
    
    results = []
    for f in files:
        out = transcribe_file(f, model=model, language=language)
        if out:
            results.append(out)
    
    return results

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="喜马拉雅播客转写器")
    parser.add_argument("--input", default=None, help="音频目录")
    parser.add_argument("--model", default=DEFAULT_MODEL, choices=["tiny","base","small","medium","large-v3"], help="Whisper模型")
    parser.add_argument("--language", default="zh", help="语言代码")
    
    args = parser.parse_args()
    
    if args.input:
        input_dir = args.input
    else:
        input_dir = os.path.join(os.path.expanduser("~"), ".qclaw", "workspace", "ximalaya")
    
    results = transcribe_all(input_dir, model=args.model, language=args.language)
    print(f"\n完成，共转写 {len(results)} 个文件")
    for r in results:
        print(f"  {r}")