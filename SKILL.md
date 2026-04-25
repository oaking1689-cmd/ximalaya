---
name: ximalaya
description: |
  喜马拉雅财经播客自动化工具箱。When the user mentions 喜马拉雅播客、下载播客音频、播客转写、财经博主录制、喜马拉雅下载 or Ximalaya audio download, use this skill. Supports: downloading audio from Ximalaya, batch transcription with Whisper, AI summarization, and KDocs integration.
---

# 喜马拉雅财经播客自动化

全流程：从下载 → 转写 → AI总结 → 推送金山文档。

## 核心流程

```
每日播客抓取 → Whisper转写 → AI摘要生成 → 写入金山文档
```

## 依赖环境

### 必需

| 组件 | 安装方式 | 说明 |
|------|----------|------|
| **Python 3.12+** | 系统已安装 | `C:\Python312\` |
| **requests** | `pip install requests` | HTTP请求 |
| **openai-whisper** | `pip install openai-whisper` | 音频转写模型 |
| **ffmpeg** | 随 DouyinLiveRecorder 自带，或 `pip install ffmpeg-python` | 音频格式处理 |

### 可选（KDocs 上传）

| 组件 | 安装方式 |
|------|----------|
| **node.exe** | `D:\Software\QClaw\resources\node\node.exe`（QClaw自带） |
| **mcporter** | 随 QClaw 安装，已在 `C:\Users\happy\AppData\Roaming\QClaw\npm-global\node_modules\mcporter\` |

### 订阅的财经播客专辑

| 主播 | 专辑ID | 备注 |
|------|--------|------|
| 药师聊投资 | 52449793 | 药师的后花园 |
| 财经马红漫 | 8967284 | 马红漫 |
| 来自股市的猩猩 | 75844821 | |
| 华飞看盘 | 3652352 | 每日大盘预判 |

专辑ID对应喜马拉雅 URL: `https://www.ximalaya.com/album/{id}`

## 脚本用法

### 1. 下载音频

```bash
python C:\Users\happy\.qclaw\skills\ximalaya\scripts\download.py
```

默认下载目录：`~/.qclaw/workspace/ximalaya/`

**逻辑**：获取订阅专辑最新3集，如有今日更新则只下载今日更新，否则下载最新一集。

### 2. 转写音频

```bash
python C:\Users\happy\.qclaw\skills\ximalaya\scripts\transcribe.py --input "C:\Users\happy\.qclaw\workspace\ximalaya" --model small
```

**模型选择**：
- `tiny` / `base`：速度快，质量一般
- `small`：推荐，速度与质量平衡（约27秒/集）
- `medium` / `large-v3`：质量高，速度慢

转写结果输出为同名 `.txt` 文件，与音频文件在同一目录。

### 3. AI 总结（人工流程）

读取转写后的 `.txt` 文件，用 AI 生成以下格式总结：

```
# 喜马拉雅财经播客日报 - YYYY-MM-DD

## 一、各主播内容概括
[每个主播的标题、核心观点、关键内容]

## 二、关键结论
### 短线（1-3日）
### 中线（1-3月）
### 长线（6-12月）

## 三、风险提示
[列出主要风险]

---
生成时间 | 数据来源 | 处理方式
```

### 4. 写入金山文档（可选）

**前提**：KDocs 已配置 mcporter（`kdocs-qclaw` MCP server）

上传总结到金山文档智能文档（`.otl`）：

```python
import subprocess, json

node_path = r"D:\Software\QClaw\resources\node\node.exe"
mcporter_js = r"C:\Users\happy\AppData\Roaming\QClaw\npm-global\node_modules\mcporter\dist\cli.js"

args = {
    "file_id": "文档的file_id",
    "content": "总结内容（Markdown格式）",
    "pos": "begin"
}

result = subprocess.run(
    [node_path, mcporter_js, "call", "kdocs-qclaw", "otl.insert_content",
     "--output", "json", "--args", json.dumps(args, ensure_ascii=False)],
    capture_output=True, text=True, encoding="utf-8"
)
print(result.stdout)
```

**常用 KDocs 工具**：
- `kdocs-qclaw.create_file` — 创建文档
- `kdocs-qclaw.otl.insert_content` — 插入内容（pos: "begin" / "end"）
- `kdocs-qclaw.get_file_link` — 获取文档分享链接

## 文件路径速查

| 用途 | 路径 |
|------|------|
| 下载音频目录 | `~\.qclaw\workspace\ximalaya\` |
| 转写脚本 | `~\.qclaw\skills\ximalaya\scripts\transcribe.py` |
| node.exe | `D:\Software\QClaw\resources\node\node.exe` |
| mcporter | `~\AppData\Roaming\QClaw\npm-global\node_modules\mcporter\` |
| ffmpeg（备用） | `~\.qclaw\tools\douyin-recorder\DouyinLiveRecorder_v4.0.7\ffmpeg\bin\ffmpeg.exe` |

## 常见问题

**Q: 下载失败？**
→ 检查网络，尝试手动访问 `https://www.ximalaya.com/album/{id}` 确认专辑可访问

**Q: 转写卡住？**
→ Whisper 首次运行需下载模型（约500MB），耐心等待；建议用 `small` 模型

**Q: KDocs 上传失败？**
→ 确认 mcporter 配置正确，file_id 有效，content 不含非法字符