---
name: music-creator-lyria3
description: Google Lyria 3 歌曲生成工作流（Gemini API，无需浏览器/CAPTCHA）。支持自定义歌词、风格标签、纯音乐、中文歌词，输出 MP3 到 ~/Music/lyria。完全替代 Suno 的自动化生成通道。
allowed-tools: Bash, Read, Edit, Write
---

# Music Creator — Lyria 3 通道

Google Lyria 3（Gemini API）生成歌曲。**纯 API 调用，无浏览器、无 CAPTCHA、无反爬问题**。是 Suno 通道（music-creator-suno）的稳定替代。

## 前置条件

1. `GEMINI_API_KEY` 环境变量（已在 `~/.openclaw/.env` 配置）
2. 网络走 clash 代理（脚本自动处理，无需手动设置）

## 快速使用

```bash
# 1. 自定义歌词（推荐，[Verse]/[Chorus] 标签控制结构；歌词较长或含特殊字符时用 --lyrics-file 从文件读取更可靠）
python3 skills/music-creator-lyria3/scripts/lyria3_generate.py \
  --lyrics "[Verse]
夏日的风轻轻吹过
阳光洒在沙滩上
[Chorus]
一起跳舞吧" \
  --tags "Chinese pop ballad, warm acoustic guitar, intimate female vocal" \
  --title "夏日之歌"

# 1b. 从文件读歌词（推荐用于长歌词/自动化）
python3 skills/music-creator-lyria3/scripts/lyria3_generate.py \
  --lyrics-file /tmp/lyrics.txt \
  --tags "Chinese pop ballad, warm acoustic guitar" \
  --title "夏日之歌"

# 2. 纯音乐
python3 skills/music-creator-lyria3/scripts/lyria3_generate.py \
  --tags "lo-fi hip hop, 85 BPM, dusty vinyl" \
  --instrumental

# 3. 简单描述
python3 skills/music-creator-lyria3/scripts/lyria3_generate.py \
  "An upbeat summer pop song in G major at 120 BPM"

# 4. 短片段（30秒，更快更便宜，用于试风格）
python3 skills/music-creator-lyria3/scripts/lyria3_generate.py \
  --tags "acoustic guitar" --instrumental --model lyria-3-clip-preview
```

## 参数说明

| 参数 | 说明 |
|------|------|
| `--lyrics` | 完整歌词，可用 `[Verse]/[Chorus]/[Bridge]` 标签控制结构 |
| `--lyrics-file` | 从文件读歌词（推荐，避免 shell 转义问题） |
| `--tags` | 英文风格描述：乐器、BPM、调性、情绪、人声 |
| `--title` | 歌曲标题 |
| `--instrumental` | 纯音乐模式 |
| `--model` | `lyria-3-pro-preview`（完整歌曲，默认）/ `lyria-3-clip-preview`（30秒片段） |
| `--out` | 输出目录（默认 `~/Music/lyria`） |

## 输出

- MP3 文件：`~/Music/lyria/<标题>_<时间戳>.mp3`（44.1kHz 立体声）
- 歌词文件：同名 `.txt`
- 实时日志：`/tmp/lyria/last_prompt.txt`

## 与 Suno 通道的区别

| | Lyria 3（本通道） | Suno（music-creator-suno） |
|---|---|---|
| 调用方式 | Gemini API，纯命令行 | ocli + CloakBrowser |
| CAPTCHA | ❌ 无 | ✅ 有（可能卡住） |
| 生成时间 | 2-5 分钟 | 3-7 分钟 |
| 歌词语言 | 提示词语言（中文歌词直接写中文） | 需英文 tags |
| 输出格式 | MP3 | MP3/WAV（需 Pro 订阅） |
| 稳定性 | 高（官方 API） | 依赖反爬成功率 |

## 最佳实践

1. **先用 Clip 试风格**：`--model lyria-3-clip-preview`（30秒，快），满意后再用 Pro 生成完整歌曲
2. **提示词要具体**：写清 BPM、调性、乐器、情绪，效果更好
3. **中文歌词**：直接用中文写歌词，提示词描述用英文
4. **结构控制**：用 `[0:00 - 0:10] Intro` 时间戳可以精确控制段落
5. **生成后**：如需发布抖音，使用独立的 `douyin-music-publish` 技能（发布已从音乐创作拆分，见 skills/douyin-music-publish/SKILL.md）

## 已知限制

- 单次生成约 2-3 分钟歌曲，时长可通过提示词微调
- 生成带 SynthID 水印（人耳不可感知）
- 不能多轮编辑（一次生成一版）
- 生成时间较长（2-5 分钟），cron 任务需设置足够 timeout
