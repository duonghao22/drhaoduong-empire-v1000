# -*- coding: utf-8 -*-
"""
DRHAODUONG Shuhari OS V1000 — Bộ Đóng Gói Ebook Thương Mại Amazon KDP / Gumroad / Skool
Xuất trọn bộ đơn ngữ tiếng Việt thuần khiết (Unicode NFC, 0 dấu tổ hợp rời, 0 Markdown thô, 0 từ cấm):
1. EBOOK_SHUHARI_DRHAODUONG_VN_CHUAN.html
2. EBOOK_SHUHARI_DRHAODUONG_VN_CHUAN.docx (python-docx)
3. EBOOK_SHUHARI_DRHAODUONG_VN_CHUAN.pdf  (ReportLab 6x9 inches, nhúng font TrueType Windows times.ttf / timesbd.ttf)
4. EBOOK_SHUHARI_DRHAODUONG_VN_CHUAN.epub (EPUB3 chuẩn zipfile)
5. COVER_SHUHARI_DRHAODUONG_1600x2560_VN_CHUAN.png (1600x2560px, bìa 3 màu Quiet Luxury, font TrueType Windows)
6. SEO_AMAZON_KDP_GUMROAD_VN_CHUAN.txt (Mô tả sách + 7 từ khóa ngách)
"""
import datetime as dt
import html
import json
import sys
import unicodedata
import uuid
import zipfile
from pathlib import Path
from typing import Dict, List

from docx import Document
from docx.shared import Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.pagesizes import inch
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT_DIR / "03_Hoc_Lieu_4D_Va_Ebook"
POSTS_JSON = ROOT_DIR / "data" / "posts.json"
PROGRESS_JSON = ROOT_DIR / "04_Cau_Hinh_Mo_Rong" / "shuhari_progress.json"

FONT_SERIF = r"C:\Windows\Fonts\times.ttf"
FONT_SERIF_BOLD = r"C:\Windows\Fonts\timesbd.ttf"
FONT_SANS_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
FONT_SANS = r"C:\Windows\Fonts\arial.ttf"

BOOK_TITLE = "BẢO DƯỠNG CỖ XE ĐỜI NGƯỜI"
BOOK_SUBTITLE = "Bảy nguyên lý Thân – Tâm – Trí và hệ thống 1-1-1 dành cho nam giới ngoài 35 tuổi"
AUTHOR = "DRHAODUONG"
DISCLAIMER = (
    "Lưu ý giáo dục: Ấn phẩm này chia sẻ kinh nghiệm sống, thói quen sinh hoạt và phương pháp tổ chức "
    "công việc tinh gọn nhằm mục đích tham khảo và nâng cao nhận thức cá nhân. Nội dung không thay thế "
    "tư vấn chuyên môn y tế hay quyết định tài chính riêng biệt."
)


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", str(s or ""))


def build_chapters() -> List[Dict[str, str]]:
    pains = []
    if PROGRESS_JSON.exists():
        try:
            pains = json.loads(PROGRESS_JSON.read_text(encoding="utf-8")).get("pains", [])
        except Exception:
            pains = []

    chapters: List[Dict[str, str]] = [
        {
            "title": "Chương 1: Khởi đầu từ ba đồng hồ Thân – Tâm – Trí",
            "essence": "Cỗ xe đời người muốn đi xa bền bỉ cần kiểm tra ba đồng hồ áp suất trước khi tăng tốc: thể lực, độ tĩnh tâm và độ sáng trí.",
            "example": "Thay vì mở điện thoại ngay lúc thức giấc, bạn dành sáu mươi giây uống nước ấm, thở chậm và tự chấm điểm ba trục từ một đến mười.",
            "application": "Duy trì nghi thức sáu mươi giây này liên tục trong mười bốn ngày để nhận diện sớm dấu hiệu ngọn đèn sắp cạn dầu.",
        },
        {
            "title": "Chương 2: Bảo dưỡng giấc ngủ và nhịp sinh học 24 giờ",
            "essence": "Ngủ sâu chính là lần thay dầu êm ái cho động cơ cơ thể sau một ngày dài chịu nhiều áp lực quyết định.",
            "example": "Cất điện thoại xa giường ngủ ba mươi phút trước 22 giờ 30 và viết một dòng biết ơn giúp đầu óc lắng xuống tự nhiên.",
            "application": "Giữ cố định giờ nghỉ và giờ thức dậy, đi bộ nhẹ hai mươi phút đón nắng sớm mỗi ngày.",
        },
        {
            "title": "Chương 3: Ưu tiên Ô 2 Kim Cương giữa cơn bão việc gấp",
            "essence": "Người bận rộn suốt ngày nhưng vẫn đứng yên là vì dồn sức cho việc gấp mà bỏ quên việc quan trọng dài hạn.",
            "example": "Dành ba mươi phút buổi sáng cho sức bền, gia đình và tri thức lõi trước khi mở hộp thư công việc.",
            "application": "Mỗi tối ghi đúng một việc Ô 2 Kim Cương cho sáng hôm sau để không bị cuốn theo tin nhắn phát sinh.",
        },
        {
            "title": "Chương 4: Gốc bonsai vững vàng trước biến động",
            "essence": "Càng từng trải, giá trị của bạn càng nằm ở khả năng nhìn chậm, chọn đúng và giữ sự bình tĩnh khi hoàn cảnh đổi chiều.",
            "example": "Gốc bonsai bám sâu vào đá qua nhiều mùa giông bão nên cành nhánh vẫn đứng vững khi gió lớn ập đến.",
            "application": "Mỗi khi gặp tin bất ngờ, hít thở chậm ba nhịp sâu trước khi đưa ra lời nói hoặc quyết định quan trọng.",
        },
        {
            "title": "Chương 5: Quy tắc 80–10–10 khi làm chủ công nghệ AI",
            "essence": "Bạn không cần trở thành lập trình viên mới dùng được công nghệ. Chỉ cần giữ phần đầu là ý định rõ và phần cuối là kiểm duyệt.",
            "example": "Một câu nói mộc mạc được hệ thống chuyển hóa thành bài viết, học liệu bốn chiều và video ngắn đồng bộ.",
            "application": "Áp dụng chuỗi công cụ miễn phí trên máy cá nhân để bảo toàn dữ liệu và tiết kiệm chi phí dài hạn.",
        },
        {
            "title": "Chương 6: Đóng gói kinh nghiệm sống thành thang giá trị 4 tầng",
            "essence": "Trải nghiệm thật của người ngoài 35 tuổi là tài sản quý khi được sắp xếp rõ ràng theo cấu trúc Bản chất, Ví dụ và Ứng dụng.",
            "example": "Từ quà tặng miễn phí một trang đến sổ tay thực hành, sách điện tử và cố vấn trực tiếp một kèm một.",
            "application": "Mỗi tuần chuyển hóa một chủ đề trọng tâm của nam giới ngoài 35 tuổi thành học liệu thực hành không ghi đè.",
        },
        {
            "title": "Chương 7: Đi chậm một nhịp để đi xa nhiều năm",
            "essence": "Kỷ luật nhỏ lặp lại êm ái có sức mạnh bền hơn những đợt bứt tốc ngắn ngày rồi kiệt sức.",
            "example": "Duy trì một bước dưới mười lăm phút mỗi sáng kết hợp nhật ký biết ơn chín mươi mốt ngày giúp nhịp sống ổn định.",
            "application": "Rà soát tiến độ mỗi sáng Chủ Nhật, giữ chốt kiểm duyệt con người và tiếp tục bồi đắp kho tri thức kiểm chứng.",
        },
    ]

    if pains:
        extra = "; ".join(p["title"] for p in pains[:3])
        chapters[0]["example"] += nfc(f" Các chủ đề trọng tâm gồm: {extra}.")
    return chapters


def write_html(chapters: List[Dict[str, str]], out_path: Path) -> None:
    parts = []
    for ch in chapters:
        parts.append(
            f"<section class='ch'><h2>{html.escape(nfc(ch['title']))}</h2>"
            f"<p><strong>Bản chất:</strong> {html.escape(nfc(ch['essence']))}</p>"
            f"<p><strong>Ví dụ:</strong> {html.escape(nfc(ch['example']))}</p>"
            f"<p><strong>Ứng dụng:</strong> {html.escape(nfc(ch['application']))}</p></section>"
        )
    doc = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<title>{html.escape(nfc(BOOK_TITLE))} — {AUTHOR}</title>
<style>
*{{box-sizing:border-box}}
body{{font-family:'Times New Roman',Arial,sans-serif;max-width:740px;margin:40px auto;padding:0 24px;color:#0F172A;line-height:1.75}}
.cover{{background:#0B1120;color:#F1F5F9;padding:36px 28px;border-radius:14px;border:2px solid #D4AF37;margin-bottom:32px;text-align:center}}
.cover h1{{color:#D4AF37;margin:0 0 10px;font-size:28px}}
.cover .sub{{color:#CBD5E1;font-size:16px;margin-bottom:16px}}
.cover .author{{color:#10B981;font-weight:700;letter-spacing:1.2px}}
.ch{{margin:22px 0;padding:18px 20px;background:#F8FAFC;border-left:4px solid #10B981;border-radius:8px}}
.ch h2{{color:#0F172A;margin:0 0 10px;font-size:20px}}
.disclaimer{{margin-top:34px;padding:16px 18px;background:#FEF9EC;border:1px solid #D4AF37;border-radius:8px;font-size:13.5px;color:#334155}}
</style>
</head>
<body>
<div class="cover">
  <h1>{html.escape(nfc(BOOK_TITLE))}</h1>
  <div class="sub">{html.escape(nfc(BOOK_SUBTITLE))}</div>
  <div class="author">TÁC GIẢ: {AUTHOR}</div>
</div>
{''.join(parts)}
<div class="disclaimer">{html.escape(nfc(DISCLAIMER))}</div>
</body>
</html>"""
    out_path.write_text(nfc(doc), encoding="utf-8")


def write_docx(chapters: List[Dict[str, str]], out_path: Path) -> None:
    d = Document()
    h = d.add_heading(nfc(BOOK_TITLE), level=0)
    for run in h.runs:
        run.font.color.rgb = RGBColor(0x0B, 0x11, 0x20)
    p_sub = d.add_paragraph(nfc(BOOK_SUBTITLE))
    p_sub.runs[0].italic = True
    p_auth = d.add_paragraph(nfc(f"Tác giả: {AUTHOR}"))
    p_auth.runs[0].bold = True
    d.add_page_break()

    for ch in chapters:
        d.add_heading(nfc(ch["title"]), level=1)
        for lbl, key in [("Bản chất: ", "essence"), ("Ví dụ: ", "example"), ("Ứng dụng: ", "application")]:
            para = d.add_paragraph()
            r1 = para.add_run(nfc(lbl))
            r1.bold = True
            r1.font.size = Pt(11)
            r2 = para.add_run(nfc(ch[key]))
            r2.font.size = Pt(11)

    d.add_page_break()
    pd = d.add_paragraph(nfc(DISCLAIMER))
    pd.runs[0].italic = True
    d.save(str(out_path))


def write_pdf(chapters: List[Dict[str, str]], out_path: Path) -> None:
    pdfmetrics.registerFont(TTFont("VNSerif", FONT_SERIF))
    pdfmetrics.registerFont(TTFont("VNSerifBold", FONT_SERIF_BOLD))

    s_title = ParagraphStyle("Title", fontName="VNSerifBold", fontSize=22, leading=28, textColor="#0B1120", spaceAfter=12)
    s_sub = ParagraphStyle("Sub", fontName="VNSerif", fontSize=12, leading=18, textColor="#334155", spaceAfter=16)
    s_h2 = ParagraphStyle("H2", fontName="VNSerifBold", fontSize=14, leading=20, textColor="#065F46", spaceBefore=12, spaceAfter=6)
    s_body = ParagraphStyle("Body", fontName="VNSerif", fontSize=11, leading=16.5, textColor="#1E293B", spaceAfter=8)
    s_disc = ParagraphStyle("Disc", fontName="VNSerif", fontSize=9.5, leading=14, textColor="#475569", spaceBefore=14)

    doc = SimpleDocTemplate(
        str(out_path),
        pagesize=(6 * inch, 9 * inch),
        leftMargin=0.65 * inch,
        rightMargin=0.65 * inch,
        topMargin=0.7 * inch,
        bottomMargin=0.7 * inch,
    )
    story = [
        Spacer(1, 1.4 * inch),
        Paragraph(html.escape(nfc(BOOK_TITLE)), s_title),
        Paragraph(html.escape(nfc(BOOK_SUBTITLE)), s_sub),
        Paragraph(html.escape(nfc(f"Tác giả: {AUTHOR}")), s_h2),
        PageBreak(),
    ]
    for ch in chapters:
        story.append(Paragraph(html.escape(nfc(ch["title"])), s_h2))
        story.append(Paragraph(f"<b>Bản chất:</b> {html.escape(nfc(ch['essence']))}", s_body))
        story.append(Paragraph(f"<b>Ví dụ:</b> {html.escape(nfc(ch['example']))}", s_body))
        story.append(Paragraph(f"<b>Ứng dụng:</b> {html.escape(nfc(ch['application']))}", s_body))
        story.append(Spacer(1, 8))

    story.append(Spacer(1, 16))
    story.append(Paragraph(html.escape(nfc(DISCLAIMER)), s_disc))
    doc.build(story)


def write_epub(chapters: List[Dict[str, str]], out_path: Path) -> None:
    book_id = f"urn:uuid:{uuid.uuid4()}"
    nav_items = "\n".join(
        f"<li><a href='ch{i}.xhtml'>{html.escape(nfc(ch['title']))}</a></li>"
        for i, ch in enumerate(chapters, 1)
    )
    manifest_ch = "\n".join(
        f"<item id='ch{i}' href='ch{i}.xhtml' media-type='application/xhtml+xml'/>"
        for i in range(1, len(chapters) + 1)
    )
    spine_ch = "\n".join(f"<itemref idref='ch{i}'/>" for i in range(1, len(chapters) + 1))

    container_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
        '<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles>'
        '</container>'
    )
    content_opf = (
        f'<?xml version="1.0" encoding="UTF-8"?>'
        f'<package xmlns="http://www.idpf.org/2007/opf" unique-identifier="uid" version="3.0">'
        f'<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">'
        f'<dc:identifier id="uid">{book_id}</dc:identifier>'
        f'<dc:title>{html.escape(nfc(BOOK_TITLE))}</dc:title>'
        f'<dc:creator>{AUTHOR}</dc:creator>'
        f'<dc:language>vi</dc:language>'
        f'<meta property="dcterms:modified">{dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}</meta>'
        f'</metadata>'
        f'<manifest>'
        f'<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>'
        f'{manifest_ch}'
        f'</manifest>'
        f'<spine>{spine_ch}</spine>'
        f'</package>'
    )
    nav_xhtml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="vi">'
        f'<head><meta charset="UTF-8"/><title>Mục lục</title></head>'
        f'<body><nav epub:type="toc"><h1>Mục lục</h1><ol>{nav_items}</ol></nav></body></html>'
    )

    with zipfile.ZipFile(out_path, "w") as zf:
        zf.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        zf.writestr("META-INF/container.xml", container_xml)
        zf.writestr("OEBPS/content.opf", content_opf)
        zf.writestr("OEBPS/nav.xhtml", nav_xhtml)
        for i, ch in enumerate(chapters, 1):
            body = (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<html xmlns="http://www.w3.org/1999/xhtml" lang="vi">'
                f'<head><meta charset="UTF-8"/><title>{html.escape(nfc(ch["title"]))}</title></head>'
                f'<body><h2>{html.escape(nfc(ch["title"]))}</h2>'
                f'<p><strong>Bản chất:</strong> {html.escape(nfc(ch["essence"]))}</p>'
                f'<p><strong>Ví dụ:</strong> {html.escape(nfc(ch["example"]))}</p>'
                f'<p><strong>Ứng dụng:</strong> {html.escape(nfc(ch["application"]))}</p>'
                + (f'<p><em>{html.escape(nfc(DISCLAIMER))}</em></p>' if i == len(chapters) else "")
                + '</body></html>'
            )
            zf.writestr(f"OEBPS/ch{i}.xhtml", nfc(body))


def write_cover_png(out_path: Path) -> None:
    w, h = 1600, 2560
    img = Image.new("RGB", (w, h), (11, 17, 32))
    draw = ImageDraw.Draw(img)

    # 3-Color Quiet Luxury Cover: Midnight Navy (#0B1120), Metallic Gold (#D4AF37), Emerald (#10B981)
    draw.rectangle([72, 72, w - 72, h - 72], outline=(212, 175, 55), width=8)
    draw.rectangle([104, 104, w - 104, h - 104], outline=(16, 185, 129), width=3)

    f_tag = ImageFont.truetype(FONT_SANS_BOLD, 42)
    f_title = ImageFont.truetype(FONT_SERIF_BOLD, 108)
    f_sub = ImageFont.truetype(FONT_SANS, 50)
    f_auth = ImageFont.truetype(FONT_SANS_BOLD, 66)

    def draw_centered_wrap(text: str, font, y_start: int, line_h: int, color, max_w: int = 1280) -> int:
        words = nfc(text).split()
        lines, cur = [], ""
        for wd in words:
            t = f"{cur} {wd}".strip()
            bb = draw.textbbox((0, 0), t, font=font)
            if bb[2] - bb[0] <= max_w:
                cur = t
            else:
                if cur:
                    lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        y = y_start
        for ln in lines:
            bb = draw.textbbox((0, 0), ln, font=font)
            x = (w - (bb[2] - bb[0])) // 2
            draw.text((x, y), ln, font=font, fill=color)
            y += line_h
        return y

    draw_centered_wrap("THÂN – TÂM – TRÍ", f_tag, 310, 58, (16, 185, 129))
    draw.line([(420, 420), (w - 420, 420)], fill=(212, 175, 55), width=5)

    y_after = draw_centered_wrap(BOOK_TITLE, f_title, 620, 136, (212, 175, 55))
    draw.line([(560, y_after + 60), (w - 560, y_after + 60)], fill=(16, 185, 129), width=5)
    draw_centered_wrap(BOOK_SUBTITLE, f_sub, y_after + 140, 74, (226, 232, 240), max_w=1200)

    # Geometric quiet-luxury emblem
    cx, cy = w // 2, 1780
    draw.ellipse([cx - 170, cy - 170, cx + 170, cy + 170], outline=(212, 175, 55), width=6)
    draw.ellipse([cx - 115, cy - 115, cx + 115, cy + 115], outline=(16, 185, 129), width=4)
    draw_centered_wrap("35+", f_title, cy - 64, 108, (248, 250, 252))

    draw_centered_wrap(f"TÁC GIẢ DUY NHẤT: {AUTHOR}", f_auth, 2170, 82, (212, 175, 55))
    draw_centered_wrap("BẢN TIẾNG VIỆT CHUẨN MỰC", f_tag, 2295, 54, (148, 163, 184))
    img.save(out_path, "PNG")


def write_seo_metadata(out_path: Path) -> None:
    content = nfc(
        f"TIÊU ĐỀ SÁCH: {BOOK_TITLE}\n"
        f"PHỤ ĐỀ: {BOOK_SUBTITLE}\n"
        f"TÁC GIẢ: {AUTHOR}\n\n"
        "MÔ TẢ SÁCH CHUẨN SEO AMAZON KDP & GUMROAD:\n"
        "Bạn có thấy sau tuổi 35, lịch làm việc vẫn dày đặc nhưng nguồn năng lượng lại hao hụt nhanh hơn trước? "
        "Cuốn cẩm nang này không nói những lý thuyết xa vời. Mình chia sẻ lại bảy nguyên lý giản dị theo cấu trúc "
        "Bản chất, Ví dụ và Ứng dụng để bạn chăm sóc lại cỗ xe đời người trên ba trục Thân, Tâm và Trí. "
        "Từng chương sách giúp bạn ngủ sâu hơn, ưu tiên đúng việc dài hạn theo Ô 2 Kim Cương, giữ tâm tĩnh như gốc bonsai "
        "qua giông bão và ứng dụng quy tắc 80–10–10 để xây dựng mô hình làm việc tinh gọn một người.\n\n"
        "BẢY TỪ KHÓA NGÁCH:\n"
        "1. bảo dưỡng sức khỏe tự nhiên nam giới 35 tuổi\n"
        "2. cân bằng thân tâm trí người bận rộn\n"
        "3. thói quen buổi sáng và giấc ngủ sâu\n"
        "4. ưu tiên ô 2 kim cương quản lý năng lượng\n"
        "5. mô hình kinh doanh một người 1-1-1\n"
        "6. ứng dụng công nghệ AI tinh gọn không cần lập trình\n"
        "7. bảo dưỡng cỗ xe đời người phát triển bản thân bền bỉ\n\n"
        f"{DISCLAIMER}\n"
    )
    out_path.write_text(content, encoding="utf-8")


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    chapters = build_chapters()

    p_html = OUT_DIR / "EBOOK_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_VN_CHUAN.html"
    p_docx = OUT_DIR / "EBOOK_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_VN_CHUAN.docx"
    p_pdf = OUT_DIR / "EBOOK_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_VN_CHUAN.pdf"
    p_epub = OUT_DIR / "EBOOK_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_VN_CHUAN.epub"
    p_cover = OUT_DIR / "BIA_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_1600x2560_VN_CHUAN.png"
    p_seo = OUT_DIR / "SEO_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_VN_CHUAN.txt"

    write_html(chapters, p_html)
    write_docx(chapters, p_docx)
    write_pdf(chapters, p_pdf)
    write_epub(chapters, p_epub)
    write_cover_png(p_cover)
    write_seo_metadata(p_seo)

    print("=== ĐÃ ĐÓNG GÓI EBOOK BẢO DƯỠNG CỖ XE ĐỜI NGƯỜI (DRHAODUONG) ===")
    all_outputs = [p_html, p_docx, p_pdf, p_epub, p_cover, p_seo]
    for p in all_outputs:
        print(f"  [OK] {p.name} ({p.stat().st_size:,} bytes)")
    try:
        sys.path.insert(0, str(ROOT_DIR / "scripts"))
        from sync_daily_report_d import mirror_files
        copied = mirror_files(all_outputs)
        print(f"  [D:] Đã sao chép {len(copied)} tệp vào D:\\BAO_CAO_HANG_NGAY\\{dt.datetime.now().strftime('%Y-%m-%d')}")
    except Exception as exc:
        print(f"  [WARN] Bỏ qua đồng bộ ổ D: {exc}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
