"""
每日/每周信息摘要 Bot 主入口
用法：
  python main.py daily      # 每日摘要（过去24h）
  python main.py weekly     # 每周总结（过去7天）
"""

import sys
from datetime import datetime, timezone, timedelta

from fetcher import fetch_all
from summarizer import build_daily_prompt, build_weekly_prompt, summarize
from push import push_feishu


def run_daily():
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    print(f"[INFO] Running daily digest for {today}")

    items = fetch_all(hours=24)
    print(f"[INFO] Fetched {len(items)} items")

    if not items:
        message = f"📰 每日信息摘要 | {today}\n\n今日各信息源均无新内容更新。"
    else:
        prompt = build_daily_prompt(items, today)
        message = summarize(prompt)

    print(message)
    print("\n[INFO] Pushing to Feishu...")
    ok = push_feishu(message)
    print(f"[INFO] Push {'succeeded' if ok else 'failed'}")


def run_weekly():
    end = datetime.now(timezone.utc)
    start = end - timedelta(days=7)
    start_str = start.strftime("%Y-%m-%d")
    end_str = end.strftime("%Y-%m-%d")
    print(f"[INFO] Running weekly digest for {start_str} - {end_str}")

    items = fetch_all(hours=168)  # 7 * 24
    print(f"[INFO] Fetched {len(items)} items")

    if not items:
        message = f"📊 周度信息总结 | {start_str} - {end_str}\n\n本周各信息源均无新内容更新。"
    else:
        prompt = build_weekly_prompt(items, start_str, end_str)
        message = summarize(prompt)

    print(message)
    print("\n[INFO] Pushing to Feishu...")
    ok = push_feishu(message)
    print(f"[INFO] Push {'succeeded' if ok else 'failed'}")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "daily"
    if mode == "weekly":
        run_weekly()
    else:
        run_daily()
