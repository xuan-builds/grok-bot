#!/usr/bin/env python3
"""Grok 小弟 — 常驻云端电脑的帮手。

Muse 忙不过来时，把任务写进任务队列 (tasks.json)，小弟逐条调 Grok API
执行并把结果写回队列。Muse 随后读取结果、汇总给用户。

用法:
    python3 grok_bot.py add "把这段文字翻译成英文: ..."   # 派任务
    python3 grok_bot.py list                              # 看队列
    python3 grok_bot.py run                               # 执行所有待办
    python3 grok_bot.py run --loop 60                     # 常驻循环, 每 60 秒扫一次
    python3 grok_bot.py status                            # 状态一览

任务格式 (tasks.json): {id, task, status, result, error, created_at, finished_at}
status: pending / done / failed
"""
import argparse
import json
import os
import sys
import time
from datetime import datetime

import grok  # same directory: xAI API client

HERE = os.path.dirname(os.path.abspath(__file__))
QUEUE = os.path.join(HERE, "tasks.json")


def load_queue():
    if not os.path.exists(QUEUE):
        return []
    with open(QUEUE, encoding="utf-8") as f:
        return json.load(f)


def save_queue(queue):
    tmp = QUEUE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(queue, f, ensure_ascii=False, indent=2)
    os.replace(tmp, QUEUE)


def cmd_add(task_text):
    queue = load_queue()
    next_id = (max((t["id"] for t in queue), default=0) + 1)
    queue.append({
        "id": next_id,
        "task": task_text,
        "status": "pending",
        "result": "",
        "error": "",
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "finished_at": "",
    })
    save_queue(queue)
    print("已派给小弟: #%d %s" % (next_id, task_text[:80]))


def cmd_list():
    queue = load_queue()
    if not queue:
        print("队列是空的。")
        return
    for t in queue:
        print("#%d [%s] %s" % (t["id"], t["status"], t["task"][:100]))
        if t["status"] == "done":
            print("   结果: %s" % (t["result"] or "")[:300])
        elif t["status"] == "failed":
            print("   失败: %s" % t["error"])


def run_once():
    queue = load_queue()
    pending = [t for t in queue if t["status"] == "pending"]
    if not pending:
        print("没有待办任务。")
        return 0
    for t in pending:
        print("小弟执行 #%d ..." % t["id"])
        res = grok.chat(t["task"])
        t["finished_at"] = datetime.now().isoformat(timespec="seconds")
        if res.get("ok"):
            t["status"] = "done"
            t["result"] = res["text"]
        else:
            t["status"] = "failed"
            t["error"] = "%s: %s" % (res.get("error"), res.get("hint", ""))
        save_queue(queue)
        print("  -> %s" % t["status"])
    return len(pending)


def cmd_status():
    key = grok.load_key()
    queue = load_queue()
    counts = {}
    for t in queue:
        counts[t["status"]] = counts.get(t["status"], 0) + 1
    print(json.dumps({
        "key_ready": bool(key),
        "key_note": "已就绪" if key else "未设置, 等 xAI API Key",
        "model": os.environ.get("GROK_MODEL", grok.DEFAULT_MODEL),
        "tasks": counts,
        "queue_file": QUEUE,
    }, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(description="Grok 小弟: 任务队列执行器")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_add = sub.add_parser("add", help="派一个任务")
    p_add.add_argument("task", nargs="+")
    sub.add_parser("list", help="查看队列")
    p_run = sub.add_parser("run", help="执行待办")
    p_run.add_argument("--loop", type=int, default=0,
                       help="常驻循环, 每 N 秒扫一次队列")
    sub.add_parser("status", help="状态一览")
    args = parser.parse_args()

    if args.cmd == "add":
        cmd_add(" ".join(args.task))
    elif args.cmd == "list":
        cmd_list()
    elif args.cmd == "run":
        if args.loop > 0:
            print("小弟常驻中, 每 %d 秒扫一次队列, Ctrl+C 停止。" % args.loop)
            while True:
                run_once()
                time.sleep(args.loop)
        else:
            run_once()
    elif args.cmd == "status":
        cmd_status()


if __name__ == "__main__":
    main()
