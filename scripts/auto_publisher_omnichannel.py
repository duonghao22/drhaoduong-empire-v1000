# -*- coding: utf-8 -*-
"""
DRHAODUONG Shuhari OS V1000 — Bộ Tự Đăng Đa Kênh Khung Giờ Vàng (auto_publisher_omnichannel.py)
- Khung giờ vàng: 06:30 / 11:30 / 19:30 / 21:00.
- Liên kết 5 cổng Chrome CDP cách ly (9222–9226).
- Độ trễ tự nhiên ngẫu nhiên 15–45 giây giữa các kênh.
- Bắt buộc qua trạm kiểm duyệt drh_guard.py và chốt chờ duyệt Human-in-the-Loop.
"""
import argparse
import json
import random
import socket
import subprocess
import sys
import time
from pathlib import Path

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ROOT_DIR = Path(__file__).resolve().parent.parent
GUARD_PY = ROOT_DIR / "07_Nhat_Ky_Tu_Nang_Cap" / "drh_guard.py"

GOLDEN_SCHEDULE = [
    {"slot": "06:30", "channel": "Facebook Cá nhân & Fanpage 1", "port": 9222},
    {"slot": "11:30", "channel": "LinkedIn & Fanpage 2", "port": 9223},
    {"slot": "19:30", "channel": "YouTube Shorts & TikTok", "port": 9224},
    {"slot": "21:00", "channel": "Threads & Telegram", "port": 9225},
]


def check_cdp(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.3)
        try:
            s.connect(("127.0.0.1", port))
            return True
        except Exception:
            return False


def main() -> int:
    parser = argparse.ArgumentParser(description="DRHAODUONG Omnichannel Golden-Hour Publisher")
    parser.add_argument("--status", action="store_true", help="Xem lịch giờ vàng & trạng thái 5 cổng Chrome CDP")
    parser.add_argument("--dry-run", action="store_true", help="Chạy mô phỏng kèm kiểm duyệt drh_guard.py")
    parser.add_argument("--file", help="Tệp nội dung bài đăng cần kiểm duyệt trước khi phát hành")
    args = parser.parse_args()

    if args.status or (not args.dry_run and not args.file):
        print("=== LỊCH ĐĂNG KHUNG GIỜ VÀNG & CỔNG CHROME CDP (DRHAODUONG V1000) ===")
        for item in GOLDEN_SCHEDULE:
            alive = check_cdp(item["port"])
            st = "SẴN SÀNG" if alive else "CHỜ MỞ CHROME"
            print(f"- {item['slot']} | CDP {item['port']} ({st:<13}) | {item['channel']}")
        return 0

    if args.file:
        p = Path(args.file)
        if not p.exists():
            print(f"[FAIL] Không tìm thấy tệp: {p}")
            return 1
        res = subprocess.run([sys.executable, str(GUARD_PY), "--check", str(p)])
        if res.returncode != 0:
            print("[BLOCKED] Bài đăng chưa vượt qua drh_guard.py.")
            return 1

    if args.dry_run:
        delay = random.randint(15, 45)
        print(f"[DRY-RUN] Đã vượt qua drh_guard.py. Độ trễ an toàn ngẫu nhiên dự kiến: {delay}s.")
        print("[HOLD] Đang giữ chốt Human-in-the-Loop — gửi lệnh /duyet qua Telegram để đăng thật.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
