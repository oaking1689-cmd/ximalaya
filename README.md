# Ximalaya Download & Transcribe Skill

喜马拉雅音频下载 + Whisper 转写工具。

## 功能

- 下载喜马拉雅音频（通过 xmly-fetcher 或直链）
- 使用 OpenAI Whisper 本地转写为文字
- 支持多模型选择

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 下载音频

```bash
python scripts/download.py --url "https://www.ximalaya.com/sound/xxx"
```

### 3. 转写

```bash
python scripts/transcribe.py --input audio.mp3 --model medium
```

## 目录结构

```
├── ffmpeg/                  # 音视频处理工具
├── scripts/
│   ├── download.py          # 音频下载脚本
│   └── transcribe.py        # 转写脚本
├── SKILL.md
└── requirements.txt
```

## 注意事项

- 部分音频可能需要 VIP 权限
- Whisper ```medium``` 模型推荐（平衡速度与准确率）
