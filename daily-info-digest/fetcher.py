"""
信息源抓取模块：Substack RSS + YouTube transcript
"""

import json
import re
import time
from datetime import datetime, timezone, timedelta
from html import unescape
from pathlib import Path

import feedparser
import requests
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import TextFormatter


def load_sources(path: str = "sources.json") -> dict:
    with open(path, "r") as f:
        return json.load(f)


def strip_html(text: str) -> str:
    """去除HTML标签，保留纯文本"""
    text = re.sub(r"<[^>]+>", " ", text)
    text = unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


# ── Substack ──────────────────────────────────────────────

def fetch_substack(sources: list[dict], hours: int = 24) -> list[dict]:
    """抓取Substack RSS，返回最近N小时内的文章"""
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
    results = []

    for src in sources:
        try:
            feed = feedparser.parse(src["feed"])
            for entry in feed.entries:
                pub = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
                if pub < cutoff:
                    continue
                content = ""
                if hasattr(entry, "content"):
                    content = strip_html(entry.content[0].value)
                elif hasattr(entry, "summary"):
                    content = strip_html(entry.summary)
                results.append({
                    "source": src["name"],
                    "type": "substack",
                    "title": entry.title,
                    "link": entry.link,
                    "published": pub.isoformat(),
                    "content": content[:5000],  # 截断过长内容
                })
        except Exception as e:
            print(f"[WARN] Substack fetch failed for {src['name']}: {e}")

    return results


# ── YouTube ───────────────────────────────────────────────

def get_channel_id(url: str) -> str | None:
    """从YouTube频道页面提取channel_id"""
    try:
        resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
        # 多种pattern匹配
        for pattern in [
            r'"externalId":"(UC[^"]+)"',
            r'"channelId":"(UC[^"]+)"',
            r'<link rel="canonical" href="https://www.youtube.com/channel/(UC[^"]+)"',
        ]:
            m = re.search(pattern, resp.text)
            if m:
                return m.group(1)
    except Exception as e:
        print(f"[WARN] Failed to get channel_id for {url}: {e}")
    return None


def get_transcript(video_id: str) -> str | None:
    """获取YouTube视频字幕"""
    try:
        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
        # 优先英文，其次任何可用语言
        try:
            transcript = transcript_list.find_transcript(["en"])
        except Exception:
            transcript = transcript_list.find_generated_transcript(["en"])
        data = transcript.fetch()
        formatter = TextFormatter()
        text = formatter.format_transcript(data)
        return text[:8000]  # 截断
    except Exception:
        return None


def fetch_youtube(sources: list[dict], hours: int = 24) -> list[dict]:
    """抓取YouTube频道最新视频+transcript"""
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
    results = []

    for src in sources:
        try:
            channel_id = get_channel_id(src["url"])
            if not channel_id:
                print(f"[WARN] Cannot find channel_id for {src['name']}")
                continue

            rss_url = f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
            feed = feedparser.parse(rss_url)

            for entry in feed.entries[:5]:  # 只看最近5个视频
                pub = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
                if pub < cutoff:
                    continue

                video_id = entry.yt_videoid if hasattr(entry, "yt_videoid") else entry.link.split("v=")[-1]
                transcript = get_transcript(video_id)

                results.append({
                    "source": src["name"],
                    "type": "youtube",
                    "title": entry.title,
                    "link": entry.link,
                    "published": pub.isoformat(),
                    "content": transcript or entry.get("summary", ""),
                    "has_transcript": transcript is not None,
                })
                time.sleep(1)  # 避免请求过快

        except Exception as e:
            print(f"[WARN] YouTube fetch failed for {src['name']}: {e}")

    return results


def fetch_all(hours: int = 24) -> list[dict]:
    """抓取所有信息源"""
    sources = load_sources()
    substack = fetch_substack(sources.get("substack", []), hours=hours)
    youtube = fetch_youtube(sources.get("youtube", []), hours=hours)
    return substack + youtube


if __name__ == "__main__":
    items = fetch_all(hours=24)
    print(json.dumps(items, ensure_ascii=False, indent=2))
