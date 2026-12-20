# -*- coding: utf-8 -*-
"""
DRHAODUONG Empire V1000 — Trạm Quản Trị 6 Công Cụ Cục Bộ CPU-Only (8101-8106)
Kiểm tra trạng thái cổng nội bộ 127.0.0.1:8101..8106 và mở nhanh bằng trình duyệt.
"""
import argparse
import json
import socket
import sys
import webbrowser
from pathlib import Path

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

CONFIG_PATH = Path(__file__).resolve().parent / "tools_hub_config.json"


def check_port(port: int, host: str = "127.0.0.1", timeout: float = 0.35) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(timeout)
        try:
            s.connect((host, port))
            return True
        except Exception:
            return False


def main() -> int:
    parser = argparse.ArgumentParser(description="DRHAODUONG 6 Offline Tools Portal (8101-8106)")
    parser.add_argument("--open", type=int, help="Mở nhanh công cụ theo cổng (8101..8106)")
    args = parser.parse_args()

    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    tools = cfg.get("tools", [])

    if args.open:
        target = next((t for t in tools if t["port"] == args.open), None)
        if target:
            webbrowser.open(target["url"])
            print(f"[OK] Đã gửi lệnh mở {target['name']} -> {target['url']}")
            return 0
        print(f"[FAIL] Không tìm thấy cổng {args.open}")
        return 1

    print("=== TRẠM 6 CÔNG CỤ CỤC BỘ CPU-ONLY (DRHAODUONG V1000) ===")
    for t in tools:
        alive = check_port(int(t["port"]))
        status = "ĐANG CHẠY" if alive else "CHỜ KHỞI ĐỘNG"
        print(f"- {t['port']} | {t['name']:<18} | {status:<14} | {t['url']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
