#!/usr/bin/env python3
"""
Lyria 3 歌曲生成脚本（Gemini API）
用法:
  python3 lyria3_generate.py --lyrics "歌词" --tags "风格" --title "标题" [--instrumental] [--out DIR]
  python3 lyria3_generate.py "简单描述" [--out DIR]

输出: MP3 文件 + 歌词文本
依赖: GEMINI_API_KEY 环境变量（~/.openclaw/.env）
"""
import argparse
import base64
import json
import os
import sys
import time
import urllib.request

API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
PROXY = "http://127.0.0.1:7898"


def load_env():
    env_file = os.path.expanduser("~/.openclaw/.env")
    if os.path.exists(env_file):
        with open(env_file) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def build_prompt(args):
    if args.instrumental:
        return f"Create a {args.tags} instrumental track. Instrumental only, no vocals."
    if args.lyrics or args.lyrics_file:
        lyrics = args.lyrics
        if args.lyrics_file:
            with open(args.lyrics_file) as f:
                lyrics = f.read().strip()
        parts = [f"Create a {args.tags} song with the following lyrics:\n\n{lyrics}"]
        if args.title:
            parts.append(f"\nSong title: {args.title}")
        return "\n".join(parts)
    return args.prompt


def api_call(prompt, model="lyria-3-pro-preview"):
    key = os.environ.get("GEMINI_API_KEY", "")
    if not key:
        print("❌ GEMINI_API_KEY 未设置", file=sys.stderr)
        sys.exit(1)

    body = json.dumps({"model": model, "input": prompt}).encode()

    # 走 clash 代理
    proxy_handler = urllib.request.ProxyHandler({"http": PROXY, "https": PROXY})
    opener = urllib.request.build_opener(proxy_handler)

    req = urllib.request.Request(
        f"{API_URL}?key={key}",
        data=body,
        headers={"Content-Type": "application/json"},
    )

    print(f"⏳ 生成中（Lyria 3 Pro，可能需要 2-5 分钟）...", file=sys.stderr)
    start = time.time()
    with opener.open(req, timeout=600) as resp:
        data = json.loads(resp.read().decode())
    print(f"✅ 生成完成，耗时 {time.time()-start:.0f}s", file=sys.stderr)
    return data


def extract_audio_text(data):
    """从 interactions 响应中提取音频和歌词"""
    audio_b64 = None
    texts = []
    for step in data.get("steps", []):
        for block in step.get("content", []):
            if block.get("type") == "audio":
                audio_b64 = block.get("data")
            elif block.get("type") == "text":
                texts.append(block.get("text", ""))
    return audio_b64, "\n".join(texts)


def main():
    parser = argparse.ArgumentParser(description="Lyria 3 歌曲生成")
    parser.add_argument("prompt", nargs="?", default="", help="Simple 模式描述")
    parser.add_argument("--lyrics", default="", help="自定义歌词（[Verse]/[Chorus] 标签）")
    parser.add_argument("--lyrics-file", default="", help="从文件读取歌词（推荐，避免 shell 转义问题）")
    parser.add_argument("--tags", default="pop", help="风格描述（英文，如 Chinese folk ballad, acoustic guitar）")
    parser.add_argument("--title", default="", help="歌曲标题")
    parser.add_argument("--instrumental", action="store_true", help="纯音乐")
    parser.add_argument("--model", default="lyria-3-pro-preview", choices=["lyria-3-pro-preview", "lyria-3-clip-preview"])
    parser.add_argument("--out", default="", help="输出目录（默认 ~/Music/lyria）")
    parser.add_argument("--dry-run", action="store_true", help="只打印请求内容不调用")
    args = parser.parse_args()

    if not args.lyrics and not args.lyrics_file and not args.instrumental and not args.prompt:
        print("❌ 需要 --lyrics / --lyrics-file / --prompt / --instrumental", file=sys.stderr)
        sys.exit(1)

    load_env()
    prompt = build_prompt(args)

    if args.dry_run:
        print(prompt)
        return

    # 保存提示词到临时文件供日志
    os.makedirs("/tmp/lyria", exist_ok=True)
    with open("/tmp/lyria/last_prompt.txt", "w") as f:
        f.write(prompt)

    data = api_call(prompt, args.model)

    if "error" in data:
        print(f"❌ API 错误: {data['error'].get('message', data['error'])}", file=sys.stderr)
        sys.exit(1)

    audio_b64, lyrics = extract_audio_text(data)
    if not audio_b64:
        print(f"❌ 响应中没有音频: {json.dumps(data)[:300]}", file=sys.stderr)
        sys.exit(1)

    # 保存音频
    out_dir = args.out or os.path.expanduser("~/Music/lyria")
    os.makedirs(out_dir, exist_ok=True)
    title = args.title or "untitled"
    safe_title = "".join(c if c.isalnum() or c in "-_" else "_" for c in title)
    ts = time.strftime("%Y%m%d-%H%M%S")
    mp3_path = os.path.join(out_dir, f"{safe_title}_{ts}.mp3")

    audio = base64.b64decode(audio_b64)
    with open(mp3_path, "wb") as f:
        f.write(audio)

    # 保存歌词
    if lyrics:
        lrc_path = mp3_path.replace(".mp3", ".txt")
        with open(lrc_path, "w") as f:
            f.write(lyrics)

    print(f"\n🎵 歌曲已生成: {mp3_path}")
    print(f"  大小: {len(audio)/1024:.0f} KB")
    if lyrics:
        print(f"  歌词: {mp3_path.replace('.mp3', '.txt')}")
        print(f"\n📝 歌词预览:\n{lyrics[:300]}")
    else:
        print("\n📝 无歌词（纯音乐或模型未返回歌词）")


if __name__ == "__main__":
    main()
