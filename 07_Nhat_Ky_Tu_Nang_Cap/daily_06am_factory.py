# -*- coding: utf-8 -*-
"""
DRHAODUONG Empire V1000 — Xưởng Tự Hành 06:00 AM (daily_06am_factory.py)
- Đồng bộ 04_Cau_Hinh_Mo_Rong/catalog.json -> catalog.json gốc.
- Kiểm duyệt nhanh index.html & catalog.json bằng drh_guard.py.
- Ghi nhật ký vận hành vào nhat_ky_tu_hoc_ai.json.
- Kích hoạt auto_publish_github.ps1 khi có thay đổi.
"""
import datetime as dt
import json
import shutil
import subprocess
import sys
from pathlib import Path

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ROOT_DIR = Path(__file__).resolve().parent.parent
CFG_CATALOG = ROOT_DIR / "04_Cau_Hinh_Mo_Rong" / "catalog.json"
ROOT_CATALOG = ROOT_DIR / "catalog.json"
GUARD_PY = ROOT_DIR / "07_Nhat_Ky_Tu_Nang_Cap" / "drh_guard.py"
HISTORY_JSON = ROOT_DIR / "07_Nhat_Ky_Tu_Nang_Cap" / "nhat_ky_tu_hoc_ai.json"
PUBLISH_PS1 = ROOT_DIR / "auto_publish_github.ps1"


def main() -> int:
    now_iso = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    print(f"=== DRHAODUONG V1000 DAILY 06:00 AM FACTORY ({now_iso}) ===")

    if CFG_CATALOG.exists():
        shutil.copy2(CFG_CATALOG, ROOT_CATALOG)
        print("[OK] Đã đồng bộ catalog.json ra thư mục gốc.")

    targets = [str(ROOT_CATALOG)]
    if (ROOT_DIR / "index.html").exists():
        targets.append(str(ROOT_DIR / "index.html"))

    qa = subprocess.run([sys.executable, str(GUARD_PY), "--check", *targets], cwd=str(ROOT_DIR))
    qa_status = "PASS" if qa.returncode == 0 else "FAIL"
    print(f"[QA] drh_guard.py -> {qa_status}")

    history = []
    if HISTORY_JSON.exists():
        try:
            history = json.loads(HISTORY_JSON.read_text(encoding="utf-8"))
        except Exception:
            history = []
    history.append({
        "timestamp": now_iso,
        "event": "daily_06am_factory",
        "author": "DRHAODUONG",
        "summary": f"Đồng bộ catalog.json, kiểm duyệt drh_guard.py: {qa_status}.",
        "http200_checked": 0,
        "status": qa_status,
    })
    HISTORY_JSON.write_text(json.dumps(history[-100:], ensure_ascii=False, indent=2), encoding="utf-8")

    if qa.returncode == 0 and PUBLISH_PS1.exists():
        git_status = subprocess.run(["git", "status", "--porcelain"], cwd=str(ROOT_DIR), capture_output=True, text=True)
        if git_status.stdout.strip():
            subprocess.run(
                ["powershell", "-ExecutionPolicy", "Bypass", "-File", str(PUBLISH_PS1)],
                cwd=str(ROOT_DIR),
            )
        else:
            print("[OK] Không có thay đổi mới cần đẩy lên GitHub Pages.")
    sync_py = ROOT_DIR / "scripts" / "sync_daily_report_d.py"
    if sync_py.exists():
        subprocess.run([sys.executable, str(sync_py), "--scan-today"], cwd=str(ROOT_DIR))
    return 0 if qa.returncode == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
