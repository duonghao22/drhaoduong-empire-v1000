# -*- coding: utf-8 -*-
"""
DRHAODUONG Empire V1000 — Trình Báo Danh & Xử Lý Hàng Đợi Khi Máy Thức Dậy (startup_reporter.py)
Chạy ngầm qua Windows Startup:
1. Gửi tin báo danh về điện thoại Telegram: "Máy tính DRHAODUONG V1000 đã thức dậy, đang xử lý hàng đợi..."
2. Đọc task_queue.json và đánh dấu hoàn tất các tác vụ hệ thống an toàn.
3. Khởi chạy bot Telegram swarm_command_center.py chạy nền (chống chạy trùng PID).
"""
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

import psutil

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent
QUEUE_PATH = ROOT_DIR / "04_Cau_Hinh_Mo_Rong" / "task_queue.json"
PID_FILE = BASE_DIR / "swarm_bot.pid"
BOT_PY = BASE_DIR / "swarm_command_center.py"

sys.path.insert(0, str(BASE_DIR))
import swarm_command_center as bot  # noqa: E402


def is_bot_running() -> bool:
    if not PID_FILE.exists():
        return False
    try:
        pid = int(PID_FILE.read_text(encoding="utf-8").strip())
        if psutil.pid_exists(pid):
            p = psutil.Process(pid)
            return "python" in p.name().lower()
    except Exception:
        return False
    return False


def process_boot_queue() -> int:
    if not QUEUE_PATH.exists():
        return 0
    try:
        data = json.loads(QUEUE_PATH.read_text(encoding="utf-8"))
    except Exception:
        return 0
    done = 0
    now_iso = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    for t in data.get("tasks", []):
        if t.get("status") == "pending" and not t.get("requires_approval", True):
            t["status"] = "completed_on_boot"
            t["completed_at"] = now_iso
            done += 1
    if done:
        QUEUE_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return done


def main() -> int:
    cfg = bot.get_config()
    q = bot.load_queue()
    pending_count = sum(1 for t in q.get("tasks", []) if t.get("status") == "pending")
    msg = (
        f"Máy tính DRHAODUONG V1000 đã thức dậy, đang xử lý hàng đợi ({pending_count} lệnh chờ)...\n"
        f"Web toàn cầu: {cfg['live_url']}"
    )
    if cfg["token"] and cfg["chat_id"]:
        bot.send_telegram(cfg["token"], cfg["chat_id"], msg)

    process_boot_queue()

    if not is_bot_running() and BOT_PY.exists():
        creationflags = 0x08000000 if sys.platform == "win32" else 0  # CREATE_NO_WINDOW
        subprocess.Popen(
            [sys.executable, str(BOT_PY)],
            cwd=str(ROOT_DIR),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=creationflags,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
