# -*- coding: utf-8 -*-
"""
DRHAODUONG Empire V1000 — Trạm Chỉ Huy Telegram 2 Chiều (swarm_command_center.py)
Điều khiển máy tính từ xa bằng điện thoại:
- /trangthai : báo CPU, RAM, ổ đĩa, link web sống và số lệnh trong hàng đợi.
- /giaoviec <nội dung> (hoặc Voice tiếng Việt) : ghi lệnh vào 04_Cau_Hinh_Mo_Rong/task_queue.json.
- /duyet : xem các tác vụ đang chờ xác nhận Human-in-the-Loop.
- /ngu : đưa máy tính vào chế độ Sleep/Hibernate.
- /tatmay : tắt máy an toàn sau 15 giây (shutdown /s /t 15).
"""
import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional

import psutil
import requests
from dotenv import load_dotenv

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent
QUEUE_PATH = ROOT_DIR / "04_Cau_Hinh_Mo_Rong" / "task_queue.json"
VOICE_INBOX = BASE_DIR / "voice_inbox"
PID_FILE = BASE_DIR / "swarm_bot.pid"
LEGACY_ENV = Path(r"C:\DRHAODUONG_SUPREME\TELEGRAM_COMMAND_CENTER\.env")

DEFAULT_LIVE_URL = "https://duonghao22.github.io/drhaoduong-empire-v1000/"


def load_env_runtime() -> None:
    local_env = BASE_DIR / ".env"
    if local_env.exists():
        load_dotenv(local_env, override=False)
    elif LEGACY_ENV.exists():
        load_dotenv(LEGACY_ENV, override=False)


def get_config() -> Dict[str, str]:
    load_env_runtime()
    token = os.environ.get("TELEGRAM_BOT_TOKEN") or os.environ.get("BOT_TOKEN") or ""
    chat_id = os.environ.get("TELEGRAM_CHAT_ID") or os.environ.get("ADMIN_CHAT_ID") or os.environ.get("CHAT_ID") or ""
    live_url = os.environ.get("LIVE_WEB_URL") or DEFAULT_LIVE_URL
    return {"token": token.strip(), "chat_id": chat_id.strip(), "live_url": live_url.strip()}


def load_queue() -> Dict:
    if QUEUE_PATH.exists():
        try:
            return json.loads(QUEUE_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"version": "1.0.0", "owner": "DRHAODUONG", "tasks": []}


def save_queue(data: Dict) -> None:
    QUEUE_PATH.parent.mkdir(parents=True, exist_ok=True)
    QUEUE_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def add_task(command: str, source: str = "telegram", requires_approval: bool = True) -> Dict:
    q = load_queue()
    now_iso = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    tid = f"T-{dt.datetime.now().strftime('%Y%m%d-%H%M%S')}"
    item = {
        "id": tid,
        "created_at": now_iso,
        "source": source,
        "command": command.strip(),
        "status": "pending",
        "requires_approval": requires_approval,
    }
    q.setdefault("tasks", []).append(item)
    save_queue(q)
    return item


def format_status(live_url: str) -> str:
    cpu = psutil.cpu_percent(interval=0.5)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("C:\\")
    q = load_queue()
    pending = sum(1 for t in q.get("tasks", []) if t.get("status") == "pending")
    return (
        "TRẠNG THÁI DRHAODUONG V1000\n"
        f"- CPU: {cpu:.1f}%\n"
        f"- RAM: {mem.percent:.1f}% ({mem.used // (1024**3)}/{mem.total // (1024**3)} GB)\n"
        f"- Ổ C: còn trống {disk.free // (1024**3)} GB\n"
        f"- Tác vụ chờ xử lý: {pending}\n"
        f"- Web toàn cầu: {live_url}"
    )


def send_telegram(token: str, chat_id: str, text: str) -> bool:
    if not token or not chat_id:
        return False
    try:
        r = requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": chat_id, "text": text},
            timeout=15,
        )
        return r.status_code == 200
    except Exception:
        return False


def download_voice(token: str, file_id: str) -> Optional[Path]:
    try:
        VOICE_INBOX.mkdir(parents=True, exist_ok=True)
        info = requests.get(f"https://api.telegram.org/bot{token}/getFile", params={"file_id": file_id}, timeout=15).json()
        fpath = info.get("result", {}).get("file_path")
        if not fpath:
            return None
        data = requests.get(f"https://api.telegram.org/file/bot{token}/{fpath}", timeout=30).content
        out = VOICE_INBOX / f"voice_{dt.datetime.now().strftime('%Y%m%d_%H%M%S')}.ogg"
        out.write_bytes(data)
        return out
    except Exception:
        return None


def handle_message(token: str, allowed_chat: str, live_url: str, msg: Dict) -> None:
    chat_id = str(msg.get("chat", {}).get("id", ""))
    if allowed_chat and chat_id != str(allowed_chat):
        return

    if "voice" in msg:
        fid = msg["voice"]["file_id"]
        saved = download_voice(token, fid)
        item = add_task(f"[VOICE] Đã lưu tệp thoại: {saved.name if saved else fid}", source="telegram_voice")
        send_telegram(token, chat_id, f"Đã ghi nhận lệnh thoại vào hàng đợi: {item['id']}. Chờ xử lý khi máy sẵn sàng.")
        return

    text = (msg.get("text") or "").strip()
    if not text:
        return

    low = text.lower()
    if low.startswith(("/start", "/help")):
        send_telegram(
            token, chat_id,
            "TRẠM CHỈ HUY DRHAODUONG V1000\n"
            "/trangthai - Xem CPU, RAM, link web và hàng đợi\n"
            "/giaoviec <nội dung> - Giao việc (hoặc gửi Voice tiếng Việt)\n"
            "/duyet - Xem các việc chờ duyệt HITL\n"
            "/ngu - Đưa máy vào chế độ Sleep\n"
            "/tatmay - Tắt máy an toàn sau 15 giây"
        )
    elif low.startswith("/trangthai"):
        send_telegram(token, chat_id, format_status(live_url))
    elif low.startswith("/giaoviec"):
        cmd_body = text[len("/giaoviec"):].strip()
        if not cmd_body:
            send_telegram(token, chat_id, "Bạn hãy nhập: /giaoviec <nội dung cần làm>")
            return
        item = add_task(cmd_body, source="telegram")
        send_telegram(token, chat_id, f"Đã lưu lệnh {item['id']} vào task_queue.json:\n{cmd_body}")
    elif low.startswith("/duyet"):
        q = load_queue()
        pend = [t for t in q.get("tasks", []) if t.get("status") == "pending"]
        if not pend:
            send_telegram(token, chat_id, "Hiện không có lệnh nào đang chờ duyệt.")
        else:
            lines = [f"- {t['id']}: {t['command']}" for t in pend[-8:]]
            send_telegram(token, chat_id, "HÀNG ĐỢI CHỜ DUYỆT HITL:\n" + "\n".join(lines))
    elif low.startswith("/ngu"):
        send_telegram(token, chat_id, "Máy tính DRHAODUONG V1000 đang chuyển sang chế độ ngủ (Sleep)...")
        if sys.platform == "win32":
            subprocess.Popen(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"])
    elif low.startswith("/tatmay"):
        send_telegram(token, chat_id, "Máy tính DRHAODUONG V1000 sẽ tắt an toàn sau 15 giây (shutdown /s /t 15).")
        if sys.platform == "win32":
            subprocess.Popen(["shutdown", "/s", "/t", "15"])
    else:
        item = add_task(text, source="telegram_free_text")
        send_telegram(token, chat_id, f"Đã ghi nhận ghi chú nhanh {item['id']} vào hàng đợi task_queue.json.")


def poll_loop() -> int:
    cfg = get_config()
    if not cfg["token"]:
        print("[INFO] Chưa cấu hình TELEGRAM_BOT_TOKEN trong .env — tạm dừng chế độ lắng nghe.")
        return 0

    PID_FILE.write_text(str(os.getpid()), encoding="utf-8")
    offset = 0
    print("[OK] Bot Telegram DRHAODUONG V1000 đang lắng nghe 2 chiều...")
    while True:
        try:
            r = requests.get(
                f"https://api.telegram.org/bot{cfg['token']}/getUpdates",
                params={"timeout": 25, "offset": offset},
                timeout=35,
            )
            if r.status_code == 200:
                for upd in r.json().get("result", []):
                    offset = max(offset, upd["update_id"] + 1)
                    if "message" in upd:
                        handle_message(cfg["token"], cfg["chat_id"], cfg["live_url"], upd["message"])
            else:
                time.sleep(5)
        except KeyboardInterrupt:
            break
        except Exception:
            time.sleep(5)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="DRHAODUONG Telegram Remote OS V1000")
    parser.add_argument("--check", action="store_true", help="Kiểm tra cấu hình sẵn sàng")
    args = parser.parse_args()
    if args.check:
        cfg = get_config()
        has_tok = "ĐÃ CÓ" if cfg["token"] else "CHƯA CÓ"
        has_chat = "ĐÃ CÓ" if cfg["chat_id"] else "CHƯA CÓ"
        print(f"[CHECK] Bot Token: {has_tok} | Chat ID: {has_chat} | Live URL: {cfg['live_url']}")
        print(format_status(cfg["live_url"]))
        return 0
    return poll_loop()


if __name__ == "__main__":
    sys.exit(main())
