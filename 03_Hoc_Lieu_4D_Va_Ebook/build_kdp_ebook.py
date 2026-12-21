# -*- coding: utf-8 -*-
"""
DRHAODUONG — Bộ Đóng Gói Ebook Thương Mại (Ổ D / Amazon KDP / Gumroad / Payhip)
Tuân thủ tuyệt đối 2 quy tắc gốc bất biến:
1. Ảnh bìa BẮT BUỘC dùng ảnh chân dung thật của Sếp (anh_goc_sep_nobg.png / anh_goc_sep.png),
   giữ nguyên khuôn mặt, nụ cười, cặp kính và thần thái trên nền Quiet Luxury (#0F172A, #D4AF37, #FAF9F6).
2. TUYỆT ĐỐI không đưa các từ "Cẩm Nang Shuhari", "Shuhari", "Suhari" lên tên sách, tiêu đề hay ảnh bìa.
   Chỉ để duy nhất TÊN EBOOK ngắn gọn, súc tích, hấp dẫn và khớp chủ đề bên trong.

Xuất trọn bộ 6 tệp đơn ngữ tiếng Việt chuẩn Unicode NFC (kèm nhúng ảnh bìa vào HTML/DOCX/PDF/EPUB):
1. BIA_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_1600x2560_VN_CHUAN.png (1600x2560px)
2. EBOOK_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_VN_CHUAN.html (nhúng ảnh bìa base64)
3. EBOOK_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_VN_CHUAN.docx (trang 1 chèn bìa thật)
4. EBOOK_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_VN_CHUAN.pdf  (khổ 6x9 inch, trang 1 chèn bìa thật, nhúng font TrueType)
5. EBOOK_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_VN_CHUAN.epub (EPUB3 có cover-image & cover.xhtml)
6. SEO_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_VN_CHUAN.txt
"""
import base64
import datetime as dt
import html
import json
import sys
import unicodedata
import uuid
import zipfile
from pathlib import Path
from typing import Dict, List

import numpy as np
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from reportlab.lib.pagesizes import inch
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image as RLImage, PageBreak, Paragraph, SimpleDocTemplate, Spacer

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT_DIR / "03_Hoc_Lieu_4D_Va_Ebook"
PROGRESS_JSON = ROOT_DIR / "04_Cau_Hinh_Mo_Rong" / "shuhari_progress.json"

PORTRAIT_NOBG = Path(r"D:\DRHAODUONG_COOHAI_SUPREME\01_LOI_DIEU_PHOI\anh_goc_sep_nobg.png")
PORTRAIT_ORIG = Path(r"D:\DRHAODUONG_COOHAI_SUPREME\01_LOI_DIEU_PHOI\anh_goc_sep.png")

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


def load_real_portrait() -> Image.Image:
    """Nạp ảnh chân dung thật đã khóa của Sếp, giữ nguyên tỉ lệ gốc."""
    if PORTRAIT_NOBG.exists():
        return Image.open(PORTRAIT_NOBG).convert("RGBA")
    if PORTRAIT_ORIG.exists():
        return Image.open(PORTRAIT_ORIG).convert("RGBA")
    raise FileNotFoundError(f"Không tìm thấy ảnh chân dung gốc tại {PORTRAIT_NOBG} hoặc {PORTRAIT_ORIG}")


def make_quiet_luxury_bg(w: int, h: int) -> Image.Image:
    """Nền Quiet Luxury sang trọng (#0F172A xanh than + ánh sáng vàng kim #D4AF37 ấm áp)."""
    y = np.linspace(0.0, 1.0, h)[:, None]
    x = np.linspace(0.0, 1.0, w)[None, :]

    # Quầng sáng studio phía sau chân dung (cx=0.5, cy=0.52)
    dist2 = ((x - 0.5) / 0.48) ** 2 + ((y - 0.50) / 0.36) ** 2
    glow = np.exp(-dist2 * 1.45)

    # Quầng vàng kim nhẹ quanh vai/vòng hào quang chủ đề
    gold_dist2 = ((x - 0.5) / 0.42) ** 2 + ((y - 0.47) / 0.24) ** 2
    gold_glow = np.exp(-gold_dist2 * 1.8) * 0.22

    # Xanh than #0F172A -> #1E293B -> pha ấm #D4AF37
    r = np.clip(15 + 19 * glow + 195 * gold_glow - 6 * y, 0, 255)
    g = np.clip(23 + 25 * glow + 150 * gold_glow - 8 * y, 0, 255)
    b = np.clip(42 + 34 * glow + 35 * gold_glow - 12 * y, 0, 255)

    arr = np.stack([r, g, b], axis=-1).astype(np.uint8)
    bg = Image.fromarray(arr).convert("RGBA")

    # Họa tiết đường cung vàng kim tinh tế biểu trưng cho "Bánh xe & 3 trục Thân–Tâm–Trí"
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    cx, cy = w // 2, 1340
    od.ellipse([cx - 560, cy - 560, cx + 560, cy + 560], outline=(212, 175, 55, 65), width=4)
    od.ellipse([cx - 485, cy - 485, cx + 485, cy + 485], outline=(250, 249, 246, 38), width=2)
    od.ellipse([cx - 640, cy - 640, cx + 640, cy + 640], outline=(212, 175, 55, 30), width=2)
    # Tia ngang tinh gọn
    od.line([(160, 1340), (310, 1340)], fill=(212, 175, 55, 70), width=2)
    od.line([(w - 310, 1340), (w - 160, 1340)], fill=(212, 175, 55, 70), width=2)

    return Image.alpha_composite(bg, overlay)


def write_cover_png(out_path: Path) -> None:
    w, h = 1600, 2560
    canvas = make_quiet_luxury_bg(w, h)

    # Nạp và ghép ảnh chân dung thật của Sếp (giữ nguyên tỉ lệ, không biến dạng khuôn mặt)
    portrait = load_real_portrait()
    target_h = 1520
    scale = target_h / float(portrait.height)
    target_w = int(round(portrait.width * scale))
    portrait_rs = portrait.resize((target_w, target_h), Image.Resampling.LANCZOS)

    # Khử viền trắng mảnh ở cạnh tách nền bằng làm mờ alpha rất nhẹ (không chạm vùng mặt bên trong)
    r_ch, g_ch, b_ch, a_ch = portrait_rs.split()
    a_eroded = a_ch.filter(ImageFilter.MinFilter(3))

    # Mờ dần alpha ở 260px cuối chân áo để hòa mượt vào nền xanh than #0F172A (không còn cạnh cắt ngang)
    a_np = np.array(a_eroded, dtype=np.float32)
    tail_h = 260
    tail_ramp = np.linspace(1.0, 0.0, tail_h) ** 1.35
    a_np[-tail_h:, :] *= tail_ramp[:, None]
    a_soft = Image.fromarray(np.clip(a_np, 0, 255).astype(np.uint8))
    portrait_clean = Image.merge("RGBA", (r_ch, g_ch, b_ch, a_soft))

    px = (w - target_w) // 2
    py = 735

    # Bóng đổ mềm phía sau vai tạo chiều sâu studio
    shadow_alpha = a_soft.filter(ImageFilter.GaussianBlur(28))
    shadow_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow_tint = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 115))
    shadow_layer.paste(shadow_tint, (px + 10, py + 18), shadow_alpha)
    canvas = Image.alpha_composite(canvas, shadow_layer)

    # Ghép chân dung thật của Sếp
    canvas.paste(portrait_clean, (px, py), portrait_clean)

    # Dải chuyển mờ nhẹ phía trên tên tác giả để tăng độ tương phản
    fade_h = 460
    fade_arr = np.zeros((h, w, 4), dtype=np.uint8)
    ramp = np.linspace(0.0, 1.0, fade_h) ** 1.5
    fade_arr[h - fade_h:, :, 0] = 15
    fade_arr[h - fade_h:, :, 1] = 23
    fade_arr[h - fade_h:, :, 2] = 42
    fade_arr[h - fade_h:, :, 3] = np.clip(ramp[:, None] * 210, 0, 255).astype(np.uint8)
    canvas = Image.alpha_composite(canvas, Image.fromarray(fade_arr))

    # Vẽ khung vàng kim & typography Quiet Luxury
    draw = ImageDraw.Draw(canvas)
    gold = (212, 175, 55, 255)
    ivory = (250, 249, 246, 255)
    shadow_col = (5, 9, 18, 210)

    draw.rectangle([58, 58, w - 58, h - 58], outline=gold, width=7)
    draw.rectangle([82, 82, w - 82, h - 82], outline=(250, 249, 246, 110), width=2)

    f_eyebrow = ImageFont.truetype(FONT_SANS_BOLD, 34)
    f_title = ImageFont.truetype(FONT_SERIF_BOLD, 108)
    f_sub = ImageFont.truetype(FONT_SANS, 44)
    f_auth = ImageFont.truetype(FONT_SANS_BOLD, 74)
    f_foot = ImageFont.truetype(FONT_SANS_BOLD, 30)

    def draw_centered_wrap(text: str, font, y_start: int, line_h: int, color, max_w: int = 1320, drop_shadow: bool = False) -> int:
        words = nfc(text).split()
        lines, cur = [], ""
        for wd in words:
            trial = f"{cur} {wd}".strip()
            bb = draw.textbbox((0, 0), trial, font=font)
            if bb[2] - bb[0] <= max_w:
                cur = trial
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
            if drop_shadow:
                draw.text((x + 4, y + 5), ln, font=font, fill=shadow_col)
            draw.text((x, y), ln, font=font, fill=color)
            y += line_h
        return y

    # Khối tiêu đề phía trên (sạch hoàn toàn, không chạm mặt Sếp)
    draw_centered_wrap("THÂN  ·  TÂM  ·  TRÍ", f_eyebrow, 148, 46, gold)
    draw.line([(560, 214), (w - 560, 214)], fill=gold, width=4)

    y_after_title = draw_centered_wrap(BOOK_TITLE, f_title, 260, 124, gold, max_w=1340, drop_shadow=True)
    draw.line([(610, y_after_title + 16), (w - 610, y_after_title + 16)], fill=(250, 249, 246, 170), width=3)
    draw_centered_wrap(BOOK_SUBTITLE, f_sub, y_after_title + 48, 60, ivory, max_w=1260, drop_shadow=True)

    # Khối tác giả phía dưới
    draw.line([(460, 2215), (w - 460, 2215)], fill=gold, width=4)
    draw_centered_wrap(AUTHOR, f_auth, 2258, 86, gold, drop_shadow=True)
    draw_centered_wrap("BẢN TIẾNG VIỆT CHUẨN MỰC", f_foot, 2368, 40, ivory)

    canvas.convert("RGB").save(out_path, "PNG", optimize=True)


def write_html(chapters: List[Dict[str, str]], cover_png: Path, out_path: Path) -> None:
    cover_b64 = base64.b64encode(cover_png.read_bytes()).decode("ascii")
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
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{html.escape(nfc(BOOK_TITLE))} — {AUTHOR}</title>
<style>
*{{box-sizing:border-box}}
body{{font-family:'Times New Roman',Arial,sans-serif;max-width:760px;margin:32px auto;padding:0 20px;color:#0F172A;background:#FAF9F6;line-height:1.75}}
.cover-wrap{{text-align:center;margin-bottom:34px;background:#0F172A;padding:18px;border-radius:16px;border:2px solid #D4AF37;box-shadow:0 18px 40px rgba(15,23,42,0.28)}}
.cover-wrap img{{max-width:100%;max-height:780px;height:auto;object-fit:contain;border-radius:10px;display:block;margin:0 auto}}
.ch{{margin:22px 0;padding:18px 22px;background:#FFFFFF;border-left:4px solid #D4AF37;border-radius:8px;box-shadow:0 4px 14px rgba(15,23,42,0.05)}}
.ch h2{{color:#0F172A;margin:0 0 10px;font-size:20px}}
.disclaimer{{margin-top:34px;padding:16px 18px;background:#FEF9EC;border:1px solid #D4AF37;border-radius:8px;font-size:13.5px;color:#334155}}
footer{{text-align:center;margin-top:20px;font-size:13px;color:#475569}}
</style>
</head>
<body>
<div class="cover-wrap">
  <img src="data:image/png;base64,{cover_b64}" alt="Bìa sách {html.escape(nfc(BOOK_TITLE))} — {AUTHOR}">
</div>
{''.join(parts)}
<div class="disclaimer">{html.escape(nfc(DISCLAIMER))}</div>
<footer>Tác giả duy nhất: {AUTHOR}</footer>
</body>
</html>"""
    out_path.write_text(nfc(doc), encoding="utf-8")


def write_docx(chapters: List[Dict[str, str]], cover_png: Path, out_path: Path) -> None:
    d = Document()
    # Trang 1: Ảnh bìa thật toàn trang
    p_img = d.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.add_run().add_picture(str(cover_png), width=Inches(5.0))
    d.add_page_break()

    # Trang 2: Trang tên sách ngắn gọn
    h = d.add_heading(nfc(BOOK_TITLE), level=0)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in h.runs:
        run.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    p_sub = d.add_paragraph(nfc(BOOK_SUBTITLE))
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.runs[0].italic = True
    p_auth = d.add_paragraph(nfc(f"Tác giả: {AUTHOR}"))
    p_auth.alignment = WD_ALIGN_PARAGRAPH.CENTER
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


def write_pdf(chapters: List[Dict[str, str]], cover_png: Path, out_path: Path) -> None:
    pdfmetrics.registerFont(TTFont("VNSerif", FONT_SERIF))
    pdfmetrics.registerFont(TTFont("VNSerifBold", FONT_SERIF_BOLD))

    s_title = ParagraphStyle("Title", fontName="VNSerifBold", fontSize=20, leading=26, textColor="#0F172A", alignment=1, spaceAfter=10)
    s_sub = ParagraphStyle("Sub", fontName="VNSerif", fontSize=11.5, leading=17, textColor="#334155", alignment=1, spaceAfter=14)
    s_h2 = ParagraphStyle("H2", fontName="VNSerifBold", fontSize=14, leading=20, textColor="#0F172A", spaceBefore=12, spaceAfter=6)
    s_body = ParagraphStyle("Body", fontName="VNSerif", fontSize=11, leading=16.5, textColor="#1E293B", spaceAfter=8)
    s_disc = ParagraphStyle("Disc", fontName="VNSerif", fontSize=9.5, leading=14, textColor="#475569", spaceBefore=14)

    doc = SimpleDocTemplate(
        str(out_path),
        pagesize=(6 * inch, 9 * inch),
        leftMargin=0.55 * inch,
        rightMargin=0.55 * inch,
        topMargin=0.55 * inch,
        bottomMargin=0.55 * inch,
    )

    # Trang 1: Bìa ảnh chân dung thật của Sếp
    cover_img = RLImage(str(cover_png), width=4.65 * inch, height=7.44 * inch)
    cover_img.hAlign = "CENTER"
    story = [
        cover_img,
        PageBreak(),
        Spacer(1, 1.5 * inch),
        Paragraph(html.escape(nfc(BOOK_TITLE)), s_title),
        Paragraph(html.escape(nfc(BOOK_SUBTITLE)), s_sub),
        Paragraph(html.escape(nfc(f"Tác giả: {AUTHOR}")), ParagraphStyle("Auth", fontName="VNSerifBold", fontSize=13, leading=18, textColor="#9A7209", alignment=1)),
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


def write_epub(chapters: List[Dict[str, str]], cover_png: Path, out_path: Path) -> None:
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
        f'<meta name="cover" content="cover-image"/>'
        f'</metadata>'
        f'<manifest>'
        f'<item id="cover-image" href="cover.png" media-type="image/png" properties="cover-image"/>'
        f'<item id="cover" href="cover.xhtml" media-type="application/xhtml+xml"/>'
        f'<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>'
        f'{manifest_ch}'
        f'</manifest>'
        f'<spine><itemref idref="cover"/>{spine_ch}</spine>'
        f'</package>'
    )
    cover_xhtml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<html xmlns="http://www.w3.org/1999/xhtml" lang="vi">'
        f'<head><meta charset="UTF-8"/><title>{html.escape(nfc(BOOK_TITLE))}</title></head>'
        f'<body style="margin:0;padding:0;text-align:center;background:#0F172A;">'
        f'<img src="cover.png" alt="Bìa {html.escape(nfc(BOOK_TITLE))}" style="max-width:100%;height:auto;object-fit:contain;"/>'
        '</body></html>'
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
        zf.writestr("OEBPS/cover.png", cover_png.read_bytes())
        zf.writestr("OEBPS/cover.xhtml", nfc(cover_xhtml))
        zf.writestr("OEBPS/nav.xhtml", nfc(nav_xhtml))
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


def write_seo_metadata(out_path: Path) -> None:
    content = nfc(
        f"TIÊU ĐỀ SÁCH: {BOOK_TITLE}\n"
        f"PHỤ ĐỀ: {BOOK_SUBTITLE}\n"
        f"TÁC GIẢ: {AUTHOR}\n\n"
        "MÔ TẢ SÁCH CHUẨN SEO AMAZON KDP & GUMROAD:\n"
        "Bạn có thấy sau tuổi 35, lịch làm việc vẫn dày đặc nhưng nguồn năng lượng lại hao hụt nhanh hơn trước? "
        "Cuốn sách này không nói những lý thuyết xa vời. Mình chia sẻ lại bảy nguyên lý giản dị theo cấu trúc "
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

    p_cover = OUT_DIR / "BIA_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_1600x2560_VN_CHUAN.png"
    p_html = OUT_DIR / "EBOOK_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_VN_CHUAN.html"
    p_docx = OUT_DIR / "EBOOK_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_VN_CHUAN.docx"
    p_pdf = OUT_DIR / "EBOOK_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_VN_CHUAN.pdf"
    p_epub = OUT_DIR / "EBOOK_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_VN_CHUAN.epub"
    p_seo = OUT_DIR / "SEO_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_VN_CHUAN.txt"

    # Tạo ảnh bìa thật trước để nhúng vào cả HTML, DOCX, PDF và EPUB
    write_cover_png(p_cover)
    write_html(chapters, p_cover, p_html)
    write_docx(chapters, p_cover, p_docx)
    write_pdf(chapters, p_cover, p_pdf)
    write_epub(chapters, p_cover, p_epub)
    write_seo_metadata(p_seo)

    print("=== ĐÃ ĐÓNG GÓI EBOOK BẢO DƯỠNG CỖ XE ĐỜI NGƯỜI (BÌA CHÂN DUNG THẬT — DRHAODUONG) ===")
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
