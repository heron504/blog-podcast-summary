"""
推送模块：发送摘要到飞书Webhook
"""

import json
import os
import requests


def push_feishu(message: str, webhook_url: str | None = None) -> bool:
    """推送文本消息到飞书群机器人"""
    url = webhook_url or os.environ.get("FEISHU_WEBHOOK_URL")
    if not url:
        print("[ERROR] FEISHU_WEBHOOK_URL not set")
        return False

    # 飞书单条消息有长度限制(约4000字符)，超长则分段发送
    max_len = 3500
    chunks = []
    if len(message) <= max_len:
        chunks = [message]
    else:
        lines = message.split("\n")
        current = ""
        for line in lines:
            if len(current) + len(line) + 1 > max_len:
                chunks.append(current)
                current = line
            else:
                current = current + "\n" + line if current else line
        if current:
            chunks.append(current)

    success = True
    for i, chunk in enumerate(chunks):
        if len(chunks) > 1:
            chunk = f"({i+1}/{len(chunks)})\n{chunk}"
        payload = {"msg_type": "text", "content": {"text": chunk}}
        try:
            resp = requests.post(url, json=payload, timeout=10)
            resp.raise_for_status()
            result = resp.json()
            if result.get("code") != 0:
                print(f"[WARN] Feishu API error: {result}")
                success = False
        except Exception as e:
            print(f"[ERROR] Feishu push failed: {e}")
            success = False

    return success
