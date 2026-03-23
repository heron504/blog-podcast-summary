"""
摘要生成模块：通过OpenRouter调用LLM生成中文段落级摘要
"""

import os
import requests


def build_daily_prompt(items: list[dict], date_str: str) -> str:
    """构建每日摘要的prompt"""
    if not items:
        return f"今天({date_str})所有信息源均无新内容。请返回一句话说明。"

    content_parts = []
    for item in items:
        content_parts.append(
            f"[{item['type'].upper()}] [{item['source']}] {item['title']}\n"
            f"Link: {item['link']}\n"
            f"Content:\n{item['content'][:3000]}\n"
        )

    articles_text = "\n---\n".join(content_parts)

    return f"""你是一个科技/投研信息助手。请将以下今天({date_str})的更新内容整理为中文段落级摘要。

要求：
- 每篇文章/视频给出3-5个要点
- 语言简练、专业、直白，适合buyside研究员快速浏览
- 按信息源分组：先Substack，后YouTube
- 只展示有更新的源，没有更新的不要出现
- 如果只有一类有更新，只展示那一类
- 每个条目附上原文/视频链接

输出格式：
📰 每日信息摘要 | {{date}}

━━━ Substack ━━━

【来源名】标题
• 要点1
• 要点2
• 要点3
🔗 链接

━━━ YouTube ━━━

【来源名】视频标题
• 要点1
• 要点2
• 要点3
🔗 链接

以下是今天的更新内容：

{articles_text}"""


def build_weekly_prompt(items: list[dict], start_date: str, end_date: str) -> str:
    """构建每周总结的prompt"""
    if not items:
        return f"本周({start_date} - {end_date})所有信息源均无新内容。请返回一句话说明。"

    content_parts = []
    for item in items:
        content_parts.append(
            f"[{item['type'].upper()}] [{item['source']}] {item['title']}\n"
            f"Published: {item['published']}\n"
            f"Link: {item['link']}\n"
            f"Content:\n{item['content'][:3000]}\n"
        )

    articles_text = "\n---\n".join(content_parts)

    return f"""你是一个科技/投研信息助手。请对本周({start_date} - {end_date})的所有更新做一份周度总结。

与每日摘要不同，周度总结需要：
1. 跨源主题归纳：提炼本周最重要的3-5个主题/趋势
2. 按主题组织：每个主题下列出相关文章/视频及核心观点
3. 附发布清单：按时间列出所有文章/视频标题+链接

语言：简练、专业、直白，适合buyside研究员。

输出格式：
📊 周度信息总结 | {{start_date}} - {{end_date}}

━━━ 本周关键主题 ━━━

🔹 主题1：xxx
综合多个源的观点概述...
相关内容：
- 【来源】标题 🔗链接

🔹 主题2：xxx
...

━━━ 本周发布清单 ━━━

Substack:
- 日期 【来源】标题 🔗链接

YouTube:
- 日期 【来源】标题 🔗链接

以下是本周的所有更新内容：

{articles_text}"""


def summarize(prompt: str) -> str:
    """通过OpenRouter调用LLM生成摘要"""
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY environment variable not set")

    # 默认模型，可通过环境变量覆盖
    model = os.environ.get("OPENROUTER_MODEL", "anthropic/claude-sonnet-4")

    resp = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": model,
            "max_tokens": 4096,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=120,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]
