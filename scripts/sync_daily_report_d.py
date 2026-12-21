# -*- coding: utf-8 -*-
"""
DRHAODUONG Shuhari OS V1000 — Bộ Đồng Bộ Tự Động Vào D:\\BAO_CAO_HANG_NGAY\\YYYY-MM-DD\\
Mọi thành phẩm mới xuất xưởng (PDF, DOCX, EPUB, HTML 4D, bài viết, báo cáo, video MP4, ảnh bìa)
đều tự động được sao chép thêm một bản (không xóa bản gốc) vào đúng 1 thư mục duy nhất trên ổ D:
  D:\\BAO_CAO_HANG_NGAY\\YYYY-MM-DD\\
    ├── 00_MUC_LUC_HOM_NAY.html
    ├── 01_Ebook_PDF_DOCX\\
    ├── 02_Bai_Viet_Va_Bao_Cao\\
    └── 03_Video_MP4_Va_Hinh_Anh\\
"""
import argparse
import datetime as dt
import html
import shutil
import sys
import unicodedata
from pathlib import Path
from typing import Iterable, List, Optional, Tuple
from urllib.parse import quote

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

DAILY_REPORT_ROOT = Path(r"D:\BAO_CAO_HANG_NGAY")
SUPREME_ROOT = Path(r"C:\DRHAODUONG_SUPREME")
V1000_ROOT = Path(__file__).resolve().parent.parent
DAILY_PKG_ROOT = SUPREME_ROOT / "THANH_PHAM_HANG_NGAY"

SUBDIRS = (
    "01_Ebook_PDF_DOCX",
    "02_Bai_Viet_Va_Bao_Cao",
    "03_Video_MP4_Va_Hinh_Anh",
)

DELIVERABLE_EXTS = {
    ".pdf", ".docx", ".epub", ".html", ".htm",
    ".md", ".txt", ".csv", ".json",
    ".mp4", ".mov", ".jpg", ".jpeg", ".png", ".webp",
}


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", str(s or ""))


def get_today_dir(date_str: Optional[str] = None) -> Path:
    day = date_str or dt.datetime.now().strftime("%Y-%m-%d")
    day_dir = DAILY_REPORT_ROOT / day
    day_dir.mkdir(parents=True, exist_ok=True)
    for sub in SUBDIRS:
        (day_dir / sub).mkdir(parents=True, exist_ok=True)
    return day_dir


def classify_target(src: Path) -> Tuple[str, str]:
    ext = src.suffix.lower()
    name_low = src.name.lower()
    parts_low = [pt.lower() for pt in src.parts]

    # Xử lý tránh trùng tên index.html của bài giảng 4D
    dst_name = src.name
    if name_low == "index.html" and "posts" in parts_low:
        dst_name = f"4D_{src.parent.name}.html"
    elif name_low in ("01_nguon_kiem_chung.md", "02_loi_chuyen_hoa_drhaoduong.md", "03_bo_bai_dang_6_kenh_first_comment.txt"):
        dst_name = f"{src.parent.name}_{src.name}"

    if ext in (".pdf", ".docx", ".epub"):
        return "01_Ebook_PDF_DOCX", dst_name
    if ext == ".png" and ("cover" in name_low or "bia_" in name_low):
        return "01_Ebook_PDF_DOCX", dst_name
    if ext in (".txt",) and any(k in name_low for k in ("seo_", "metadata_", "mo_ta_gumroad", "description_gumroad")):
        return "01_Ebook_PDF_DOCX", dst_name
    if ext in (".html", ".htm") and "ebook" in name_low:
        return "01_Ebook_PDF_DOCX", dst_name

    if ext in (".mp4", ".mov", ".jpg", ".jpeg", ".png", ".webp"):
        return "03_Video_MP4_Va_Hinh_Anh", dst_name

    return "02_Bai_Viet_Va_Bao_Cao", dst_name


def mirror_files(
    paths: Iterable[Path],
    date_str: Optional[str] = None,
    subdir: Optional[str] = None,
) -> List[Path]:
    copied: List[Path] = []
    try:
        day_dir = get_today_dir(date_str)
    except Exception as exc:
        print(f"[WARN] Không thể tạo thư mục {DAILY_REPORT_ROOT}: {exc}")
        return copied

    for raw_p in paths:
        src = Path(raw_p)
        if not src.exists() or not src.is_file():
            continue
        auto_sub, dst_name = classify_target(src)
        target_sub = subdir if subdir else auto_sub
        dst_folder = day_dir / target_sub
        dst_folder.mkdir(parents=True, exist_ok=True)
        dst = dst_folder / dst_name
        try:
            shutil.copy2(src, dst)
            copied.append(dst)
        except Exception as exc:
            print(f"[WARN] Không thể sao chép {src} -> {dst}: {exc}")

    try:
        write_daily_index_html(day_dir)
    except Exception as exc:
        print(f"[WARN] Không thể cập nhật 00_MUC_LUC_HOM_NAY.html: {exc}")
    return copied


def write_daily_index_html(day_dir: Path) -> Path:
    day_label = day_dir.name
    now_str = dt.datetime.now().strftime("%H:%M:%S %d/%m/%Y")

    labels = {
        "01_Ebook_PDF_DOCX": "01. Ebook, PDF, DOCX, EPUB & Ảnh Bìa",
        "02_Bai_Viet_Va_Bao_Cao": "02. Bài Viết, Báo Cáo, Học Liệu 4D & Kiểm Định QA",
        "03_Video_MP4_Va_Hinh_Anh": "03. Video MP4 & Lưới Kiểm Định / Hình Ảnh",
    }

    sections = []
    total_files = 0
    for sub in SUBDIRS:
        folder = day_dir / sub
        files = sorted(f for f in folder.iterdir() if f.is_file()) if folder.exists() else []
        total_files += len(files)
        if files:
            rows = []
            for f in files:
                rel = f"{sub}/{quote(f.name)}"
                kb = max(1, f.stat().st_size // 1024)
                rows.append(
                    f"<li><a href='{rel}'>{html.escape(nfc(f.name))}</a>"
                    f" <span class='sz'>({kb:,} KB)</span></li>"
                )
            body = "<ul>" + "".join(rows) + "</ul>"
        else:
            body = "<p class='empty'>Chưa có tệp trong nhóm này.</p>"
        sections.append(
            f"<section class='card'><h2>{html.escape(nfc(labels[sub]))} ({len(files)})</h2>{body}</section>"
        )

    out_html = day_dir / "00_MUC_LUC_HOM_NAY.html"
    doc = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Báo Cáo &amp; Thành Phẩm Ngày {html.escape(day_label)} — DRHAODUONG</title>
<style>
*{{box-sizing:border-box}}
body{{margin:0;background:#0B1120;color:#F1F5F9;font-family:'Segoe UI',Arial,sans-serif;padding:28px;line-height:1.6}}
main{{max-width:980px;margin:0 auto}}
h1{{color:#D4AF37;margin:0 0 6px;font-size:26px}}
.meta{{color:#94A3B8;margin:0 0 22px;font-size:14px}}
.card{{background:#151C2C;border:1px solid #26324B;border-radius:14px;padding:18px 22px;margin-bottom:16px}}
h2{{margin:0 0 12px;color:#10B981;font-size:18px}}
ul{{margin:0;padding-left:20px}}
li{{margin-bottom:7px;word-break:break-word}}
a{{color:#FDE68A;text-decoration:none}}
a:hover{{color:#10B981;text-decoration:underline}}
.sz{{color:#94A3B8;font-size:12.5px}}
.empty{{color:#64748B;margin:0}}
footer{{margin-top:26px;color:#64748B;font-size:13px;text-align:center}}
</style>
</head>
<body>
<main>
<h1>Tổng Hợp Thành Phẩm Ngày {html.escape(day_label)}</h1>
<p class="meta">Thư mục lưu trữ duy nhất: D:\\BAO_CAO_HANG_NGAY\\{html.escape(day_label)} · Tổng cộng {total_files} tệp · Cập nhật lúc {now_str}</p>
{''.join(sections)}
<footer>Tác giả duy nhất: DRHAODUONG · Đồng bộ tự động mỗi khi có thành phẩm mới</footer>
</main>
</body>
</html>"""
    out_html.write_text(nfc(doc), encoding="utf-8")
    return out_html


def scan_today(date_str: str) -> List[Path]:
    target_date = dt.datetime.strptime(date_str, "%Y-%m-%d").date()
    candidates: List[Path] = []

    # 1. Toàn bộ gói thành phẩm sáng trong C:\DRHAODUONG_SUPREME\THANH_PHAM_HANG_NGAY
    if DAILY_PKG_ROOT.exists():
        for p in DAILY_PKG_ROOT.rglob("*"):
            if not p.is_file() or p.suffix.lower() not in DELIVERABLE_EXTS:
                continue
            mt = dt.datetime.fromtimestamp(p.stat().st_mtime).date()
            if mt == target_date or date_str in str(p):
                candidates.append(p)

    # 2. Thành phẩm mới hôm nay trong DRHAODUONG_EMPIRE_V1000
    v1000_watch = [
        V1000_ROOT / "01_Kho_Tri_Thuc_HTTP200",
        V1000_ROOT / "02_Xuong_Video_Va_Nhac_0_Dong" / "output",
        V1000_ROOT / "03_Hoc_Lieu_4D_Va_Ebook",
        V1000_ROOT / "posts",
    ]
    for folder in v1000_watch:
        if not folder.exists():
            continue
        for p in folder.rglob("*"):
            if not p.is_file() or p.suffix.lower() not in DELIVERABLE_EXTS:
                continue
            if p.name.startswith("temp_"):
                continue
            mt = dt.datetime.fromtimestamp(p.stat().st_mtime).date()
            if mt == target_date:
                candidates.append(p)

    return candidates


def collect_latest_v1000() -> List[Path]:
    picks: List[Path] = []

    # Video MP4 & lưới kiểm định mới nhất
    vdir = V1000_ROOT / "02_Xuong_Video_Va_Nhac_0_Dong" / "output"
    for name in ("video_9x16.mp4", "video_16x9.mp4", "grid_audit.jpg"):
        fp = vdir / name
        if fp.exists():
            picks.append(fp)

    # Bộ Ebook thương mại độc lập song lập (_VN_CHUAN & _EN_US_CHUAN)
    edir = V1000_ROOT / "03_Hoc_Lieu_4D_Va_Ebook"
    for name in (
        "BIA_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_1600x2560_VN_CHUAN.png",
        "EBOOK_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_VN_CHUAN.html",
        "EBOOK_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_VN_CHUAN.docx",
        "EBOOK_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_VN_CHUAN.pdf",
        "EBOOK_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_VN_CHUAN.epub",
        "MO_TA_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_VN_CHUAN.txt",
        "COVER_MAINTAINING_THE_VEHICLE_OF_LIFE_DRHAODUONG_1600x2560_EN_US_CHUAN.png",
        "EBOOK_MAINTAINING_THE_VEHICLE_OF_LIFE_DRHAODUONG_EN_US_CHUAN.html",
        "EBOOK_MAINTAINING_THE_VEHICLE_OF_LIFE_DRHAODUONG_EN_US_CHUAN.docx",
        "EBOOK_MAINTAINING_THE_VEHICLE_OF_LIFE_DRHAODUONG_EN_US_CHUAN.pdf",
        "EBOOK_MAINTAINING_THE_VEHICLE_OF_LIFE_DRHAODUONG_EN_US_CHUAN.epub",
        "METADATA_AMAZON_KDP_MAINTAINING_THE_VEHICLE_OF_LIFE_EN_US_CHUAN.txt",
    ):
        fp = edir / name
        if fp.exists():
            picks.append(fp)

    # Bài giảng Web 4D mới nhất
    posts_dir = V1000_ROOT / "posts"
    if posts_dir.exists():
        post_files = sorted(posts_dir.rglob("index.html"), key=lambda p: p.stat().st_mtime, reverse=True)
        if post_files:
            picks.append(post_files[0])

    # Bản tin tri thức & Shuhari #1 mới nhất
    kdir = V1000_ROOT / "01_Kho_Tri_Thuc_HTTP200"
    pain1 = kdir / "shuhari_pain_01"
    for name in ("01_nguon_kiem_chung.md", "02_loi_chuyen_hoa_DRHAODUONG.md", "03_bo_bai_dang_6_kenh_first_comment.txt"):
        fp = pain1 / name
        if fp.exists():
            picks.append(fp)
    digests = sorted(kdir.glob("ban_tin_tri_thuc_*.html"), key=lambda p: p.stat().st_mtime, reverse=True)
    if digests:
        picks.append(digests[0])

    return picks


def main() -> int:
    parser = argparse.ArgumentParser(description="DRHAODUONG Daily Deliverable Mirror -> D:\\BAO_CAO_HANG_NGAY")
    parser.add_argument("--date", default=dt.datetime.now().strftime("%Y-%m-%d"), help="Ngày đích (YYYY-MM-DD)")
    parser.add_argument("--scan-today", action="store_true", help="Quét và sao chép mọi thành phẩm tạo trong ngày")
    parser.add_argument("--include-latest-v1000", action="store_true", help="Sao chép thêm bộ MP4/Ebook/4D mới nhất của V1000")
    parser.add_argument("--files", nargs="*", help="Danh sách tệp cụ thể cần sao chép")
    args = parser.parse_args()

    batch: List[Path] = []
    if args.files:
        batch.extend(Path(p) for p in args.files)
    if args.scan_today:
        batch.extend(scan_today(args.date))
    if args.include_latest_v1000:
        batch.extend(collect_latest_v1000())

    # Loại trùng giữ thứ tự
    seen = set()
    unique_batch: List[Path] = []
    for p in batch:
        key = str(p.resolve()) if p.exists() else str(p)
        if key not in seen:
            seen.add(key)
            unique_batch.append(p)

    copied = mirror_files(unique_batch, date_str=args.date)
    day_dir = get_today_dir(args.date)
    print(f"[OK] Đã đồng bộ {len(copied)} tệp vào: {day_dir}")
    print(f"[OK] Mục lục hôm nay: {day_dir / '00_MUC_LUC_HOM_NAY.html'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
