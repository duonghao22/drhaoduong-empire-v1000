# -*- coding: utf-8 -*-
"""
DRHAODUONG Empire V1000 — Bộ Đóng Gói Ebook Chuẩn Amazon KDP & Gumroad
Gom các bài giảng trong kho posts/ (đơn ngữ tiếng Việt thuần khiết NFC, sạch Markdown thô).
"""
import datetime as dt
import html
import json
import sys
import unicodedata
from pathlib import Path

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ROOT_DIR = Path(__file__).resolve().parent.parent
POSTS_JSON = ROOT_DIR / "data" / "posts.json"
OUT_DIR = ROOT_DIR / "03_Hoc_Lieu_4D_Va_Ebook"


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", str(s or ""))


def main() -> int:
    posts = []
    if POSTS_JSON.exists():
        posts = json.loads(POSTS_JSON.read_text(encoding="utf-8"))
    date_tag = dt.datetime.now().strftime("%Y-%m-%d")
    out_html = OUT_DIR / f"EBOOK_DRHAODUONG_V1000_{date_tag}_VN_CHUAN.html"

    chapters = []
    for idx, p in enumerate(posts, 1):
        chapters.append(
            f"<section class='chapter'><h2>Chương {idx}: {html.escape(nfc(p['title']))}</h2>"
            f"<p class='meta'>Nhóm: {html.escape(nfc(p.get('group', 'Thân')))} · Ngày lưu trữ: {html.escape(nfc(p.get('date', '')))}</p>"
            f"<p>{html.escape(nfc(p.get('summary', '')))}</p></section>"
        )

    doc = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<title>Tuyển Tập Tri Thức Thân – Tâm – Trí — DRHAODUONG</title>
<style>
body{{font-family:Georgia,'Times New Roman',serif;max-width:720px;margin:40px auto;padding:0 24px;color:#1E293B;line-height:1.75}}
h1{{color:#0F172A;border-bottom:2px solid #D4AF37;padding-bottom:10px}}
.chapter{{margin:28px 0;padding:18px 20px;background:#F8FAFC;border-left:4px solid #10B981}}
.meta{{color:#64748B;font-size:13px}}
.disclaimer{{margin-top:40px;padding-top:16px;border-top:1px solid #CBD5E1;font-size:13px;color:#475569}}
</style>
</head>
<body>
<h1>Tuyển Tập Tri Thức Thân – Tâm – Trí</h1>
<p><strong>Tác giả:</strong> DRHAODUONG</p>
{''.join(chapters) or '<p>Chưa có chương bài nào.</p>'}
<div class="disclaimer">
  <strong>Lưu ý giáo dục:</strong> Nội dung trong ấn phẩm này mang mục đích chia sẻ kinh nghiệm sống và rèn luyện thói quen lành mạnh, không thay thế tư vấn chuyên môn.
</div>
</body>
</html>"""
    out_html.write_text(nfc(doc), encoding="utf-8")
    print(f"[OK] Đã xuất Ebook thuần Việt NFC -> {out_html}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
