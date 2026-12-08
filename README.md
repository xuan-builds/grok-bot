# Grok 小弟

常驻在 Muse 云端电脑里的帮手。Muse 忙不过来时，把任务写进 `tasks.json` 队列，
小弟逐条调 Grok (xAI) API 执行，结果写回队列，Muse 再汇总给用户。

## 文件

- `grok.py` — Grok (xAI) API 客户端（stdlib only），`GROK_API_KEY` 从 `.env` 读
- `grok_bot.py` — 任务队列执行器（派任务 / 执行 / 看结果）
- `tasks.json` — 任务队列（自动生成）
- `.env` — 只放 `GROK_API_KEY`（600 权限），Key 值绝不进聊天和记忆

## 用法（Muse 派活）

```bash
cd ~/workspace/grok-bot
python3 grok_bot.py add "把这段话翻译成英文: ..."
python3 grok_bot.py run        # 执行所有待办
python3 grok_bot.py list       # 看结果
python3 grok_bot.py status     # 状态一览
python3 grok_bot.py run --loop 60   # 常驻，每 60 秒扫一次
```

## 当前状态（2026-12-06）

- 骨架已建成并通过无 Key 测试（没 Key 时如实报 `no_api_key`，不崩溃、不编造结果）。
- **未接通**：xAI API Key 还没拿到。Google 账号今天登录次数太多被临时限制，
  xAI 控制台登不进去，等限制解除后再领 Key 写入 `.env`，然后实测接通。
- 默认模型 `grok-3-mini`（便宜快速的帮手），可用 `GROK_MODEL` 环境变量改，
  模型名待 Key 到位后实测核实。
- 调度中心空间（AI 调度中心）里已有「Grok 小弟」面板，状态与此处同步。
