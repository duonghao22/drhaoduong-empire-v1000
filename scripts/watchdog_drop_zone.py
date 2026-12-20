# -*- coding: utf-8 -*-
"""
DRHAODUONG Shuhari OS V1000 — Cổng Thả Ảnh 24/7 (watchdog_drop_zone.py)
Theo dõi thư mục 01_THA_ANH_VAO_DAY/. Khi thả ảnh mới (.png/.jpg/.jpeg/.webp):
1. Đợi 3 giây cho tệp ghi hoàn tất.
2. Tự tạo bài giảng HTML 4D 5 chế độ không ghi đè (nhúng ảnh với object-fit: contain).
3. Tự tạo kịch bản video ngắn chuẩn giọng vi-VN-NamMinhNeural (rate=-6%, pitch=-2Hz).
"""
import argparse
import importlib.util
import json
import sys
import time
import unicodedata
from pathlib import Path

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ROOT_DIR = Path(__file__).resolve().parent.parent
DROP_DIR = ROOT_DIR / "01_THA_ANH_VAO_DAY"
PUBLISH_PY = ROOT_DIR / "03_Hoc_Lieu_4D_Va_Ebook" / "publish_4d_post.py"
VIDEO_DIR = ROOT_DIR / "02_Xuong_Video_3_Trong_1_0_Dong"
SUPPORTED_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def load_publish_module():
    spec = importlib.util.spec_from_file_location("pub4d_drop", PUBLISH_PY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def process_image(img_path: Path, render_video: bool = False) -> Path:
    stem_title = unicodedata.normalize("NFC", img_path.stem.replace("_", " ").replace("-", " ").title())
    pub = load_publish_module()
    cards = [
        {
            "front_title": "Lướt qua ảnh rồi quên ngay",
            "front_body": "Lưu nhiều ảnh đẹp nhưng không chuyển hóa thành hành động nhỏ.",
            "back_title": "Chắt lọc một ý cốt lõi",
            "back_body": "Rút ra đúng một câu áp dụng cho trục Thân – Tâm – Trí hôm nay.",
        },
        {
            "front_title": "Chờ đầy đủ tài liệu mới làm",
            "front_body": "Cầu toàn khiến những ý tưởng hay bị cất kỹ trong thư mục.",
            "back_title": "Đóng gói ngay từ 1 tấm ảnh",
            "back_body": "Từ một hình ảnh gợi ý, xuất ngay học liệu 4D sạch đẹp để chia sẻ.",
        },
        {
            "front_title": "Để ảnh rời rạc khó tìm lại",
            "front_body": "Dữ liệu phân tán làm tốn thời gian mỗi khi cần trích dẫn.",
            "back_title": "Lưu gọn vào kho posts/",
            "back_body": "Mọi bài mới giữ nguyên lịch sử và không bao giờ ghi đè bài cũ.",
        },
    ]
    out_html = pub.publish_post(
        title=f"Góc Nhìn Từ Ảnh: {stem_title}",
        group="Trí",
        summary=f"Học liệu 4D được tạo tự động từ ảnh {img_path.name} qua Cổng Thả Ảnh 24/7 của DRHAODUONG.",
        essence="Một hình ảnh rõ ràng đôi khi đánh thức suy nghĩ sâu hơn cả trang chữ dài.",
        example="Dừng lại 10 giây quan sát chi tiết trung tâm của bức ảnh và liên hệ với nhịp sống tuần này.",
        application="Bật nút Đọc Giọng AI hoặc Bút Vẽ bên dưới để ghi chú trực tiếp ý tưởng nảy ra.",
        cards=cards,
        hero_image_path=img_path,
    )
    script_json = VIDEO_DIR / f"drop_{img_path.stem}.json"
    script_json.write_text(
        json.dumps({
            "title": stem_title,
            "author": "DRHAODUONG",
            "voice": "vi-VN-NamMinhNeural",
            "rate": "-6%",
            "pitch": "-2Hz",
            "bgm_db": -18,
            "scenes": [
                {"badge": "CỔNG THẢ ẢNH 24/7", "headline": stem_title, "subtitle": "Một góc nhìn tĩnh tại trên hành trình Thân – Tâm – Trí cùng DRHAODUONG."}
            ],
        }, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"[OK] Đã tạo học liệu 4D từ {img_path.name} -> {out_html}")
    if render_video:
        import subprocess
        subprocess.run([sys.executable, str(VIDEO_DIR / "cinema_v1000_factory.py"), "--script", str(script_json)])
    return out_html


class DropHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            return
        p = Path(event.src_path)
        if p.suffix.lower() not in SUPPORTED_EXTS:
            return
        print(f"[DETECT] Phát hiện ảnh mới: {p.name} — đợi 3 giây...")
        time.sleep(3)
        if p.exists():
            try:
                process_image(p, render_video=True)
            except Exception as exc:
                print(f"[WARN] Lỗi xử lý ảnh {p.name}: {exc}")


def main() -> int:
    parser = argparse.ArgumentParser(description="DRHAODUONG 24/7 Image Drop Zone (watchdog)")
    parser.add_argument("--self-test", action="store_true", help="Kiểm tra khởi tạo watchdog không chặn")
    args = parser.parse_args()

    DROP_DIR.mkdir(parents=True, exist_ok=True)
    if args.self_test:
        obs = Observer()
        obs.schedule(DropHandler(), str(DROP_DIR), recursive=False)
        obs.start()
        time.sleep(0.3)
        obs.stop()
        obs.join(timeout=2)
        print(f"[SELF-TEST] Watchdog OK | Theo dõi thư mục: {DROP_DIR}")
        return 0

    print(f"=== CỔNG THẢ ẢNH 24/7 DRHAODUONG ĐANG CHẠY: {DROP_DIR} ===")
    obs = Observer()
    obs.schedule(DropHandler(), str(DROP_DIR), recursive=False)
    obs.start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        obs.stop()
    obs.join()
    return 0


if __name__ == "__main__":
    sys.exit(main())
