# Daily Info Digest Bot

每日/每周自动抓取 Substack + YouTube 更新，生成中文摘要，推送到飞书。

## 部署到 GitHub Actions（推荐，无需开机）

### 1. 创建 Private Repo
```bash
gh repo create daily-info-digest --private
cd daily-info-digest
# 把本项目所有文件复制进来
git add -A && git commit -m "init" && git push
```

### 2. 配置 Secrets
在 GitHub repo → Settings → Secrets and variables → Actions 中添加：

| Secret | 值 |
|--------|-----|
| `OPENROUTER_API_KEY` | 你的 OpenRouter API key |
| `FEISHU_WEBHOOK_URL` | `https://open.feishu.cn/open-apis/bot/v2/hook/xxx` |

可选：在 Variables 中添加 `OPENROUTER_MODEL` 来切换模型（默认 `anthropic/claude-sonnet-4`，也可以用 `google/gemini-2.5-flash` 等更便宜的模型）。

### 3. 完成
- 每日摘要：每天北京时间 8:00 自动运行
- 每周总结：每周日北京时间 20:00 自动运行
- 也可以在 Actions 页面手动触发

## 增删信息源

编辑 `sources.json`，push 到 repo 即可生效。格式：

```json
{
  "substack": [
    {"name": "显示名", "feed": "https://xxx.substack.com/feed"}
  ],
  "youtube": [
    {"name": "显示名", "url": "https://www.youtube.com/@xxx"}
  ]
}
```

## 本地运行

```bash
pip install -r requirements.txt
export OPENROUTER_API_KEY=sk-or-xxx
export FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/xxx
# 可选：切换模型
# export OPENROUTER_MODEL=google/gemini-2.5-flash
python main.py daily   # 或 weekly
```

## 费用估算

- GitHub Actions：免费（private repo 每月 2000 分钟，此任务每次约 2-3 分钟）
- OpenRouter：取决于选的模型，Sonnet 每次约 $0.01-0.05，月均 ~$1-2；用 Gemini Flash 更便宜
