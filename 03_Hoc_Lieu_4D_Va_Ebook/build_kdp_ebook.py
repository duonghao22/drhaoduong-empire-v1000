# -*- coding: utf-8 -*-
"""
DRHAODUONG — Bộ Đóng Gói Ebook Thương Mại ĐỘC LẬP SONG LẬP (_VN_CHUAN & _EN_US_CHUAN)
Tuân thủ tuyệt đối 3 quy tắc gốc bất biến:
1. ĐƠN NGỮ THUẦN KHIẾT: Luôn xuất 02 bản độc lập tách biệt hoàn toàn:
   - _VN_CHUAN: 100% tiếng Việt chuẩn chính tả Việt Nam (Unicode NFC, font Windows TrueType, 0 tiếng Anh, 0 từ cấm).
   - _EN_US_CHUAN: 100% tiếng Anh chuẩn Mỹ (khổ 6x9 inches cho Amazon KDP, 0 dấu tiếng Việt, 0 từ cấm).
2. ẢNH BÌA CHÂN DUNG THẬT: Dùng ảnh tách nền anh_goc_sep_nobg.png (từ ảnh gốc anh_goc_sep.png),
   giữ nguyên khuôn mặt, nụ cười, cặp kính và thần thái trên nền Quiet Luxury (#0F172A, #D4AF37, #FAF9F6),
   kèm metadata PNG DRHAODUONG_FONT_TTF=timesbd.ttf.
3. TÊN SÁCH NGẮN GỌN: Tuyệt đối không đưa các từ bị cấm đặt tên lên tiêu đề hay ảnh bìa.
"""
import base64
import datetime as dt
import html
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
from PIL.PngImagePlugin import PngInfo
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

PORTRAIT_NOBG = Path(r"D:\DRHAODUONG_COOHAI_SUPREME\01_LOI_DIEU_PHOI\anh_goc_sep_nobg.png")
PORTRAIT_ORIG = Path(r"D:\DRHAODUONG_COOHAI_SUPREME\01_LOI_DIEU_PHOI\anh_goc_sep.png")

FONT_SERIF = r"C:\Windows\Fonts\times.ttf"
FONT_SERIF_BOLD = r"C:\Windows\Fonts\timesbd.ttf"
FONT_SANS_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
FONT_SANS = r"C:\Windows\Fonts\arial.ttf"

AUTHOR = "DRHAODUONG"


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", str(s or ""))


def get_vn_edition() -> Dict:
    return {
        "lang": "vi",
        "title": "BẢO DƯỠNG CỖ XE ĐỜI NGƯỜI",
        "subtitle": "Bảy nguyên lý Thân – Tâm – Trí và hệ thống làm việc tinh gọn dành cho nam giới ngoài 35 tuổi",
        "eyebrow": "THÂN  ·  TÂM  ·  TRÍ",
        "cover_footer": "BẢN TIẾNG VIỆT CHUẨN MỰC",
        "author_label": f"Tác giả: {AUTHOR}",
        "toc_title": "Mục lục",
        "labels": ("Bản chất: ", "Ví dụ: ", "Ứng dụng: "),
        "disclaimer": (
            "Miễn trừ trách nhiệm y tế: Ấn phẩm này chia sẻ kinh nghiệm sống, thói quen sinh hoạt lành mạnh "
            "và phương pháp tổ chức công việc tinh gọn nhằm mục đích giáo dục và tham khảo cá nhân. "
            "Nội dung không thay thế chẩn đoán hay chỉ định chuyên môn y tế riêng biệt."
        ),
        "chapters": [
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
                "title": "Chương 3: Ưu tiên việc quan trọng dài hạn giữa cơn bão việc gấp",
                "essence": "Người bận rộn suốt ngày nhưng vẫn đứng yên là vì dồn sức cho việc gấp mà bỏ quên việc quan trọng dài hạn.",
                "example": "Dành ba mươi phút buổi sáng cho sức bền, gia đình và tri thức cốt lõi trước khi mở hộp thư công việc.",
                "application": "Mỗi tối ghi đúng một việc quan trọng nhất cho sáng hôm sau để không bị cuốn theo tin nhắn phát sinh.",
            },
            {
                "title": "Chương 4: Gốc cây vững vàng trước biến động",
                "essence": "Càng từng trải, bản lĩnh của bạn càng nằm ở khả năng nhìn chậm, chọn đúng và giữ sự bình tĩnh khi hoàn cảnh đổi chiều.",
                "example": "Gốc cây lâu năm bám sâu vào đá qua nhiều mùa giông bão nên cành nhánh vẫn đứng vững khi gió lớn ập đến.",
                "application": "Mỗi khi gặp tin bất ngờ, hít thở chậm ba nhịp sâu trước khi đưa ra lời nói hoặc quyết định quan trọng.",
            },
            {
                "title": "Chương 5: Quy tắc 80–10–10 khi ứng dụng công nghệ tự động",
                "essence": "Bạn không cần trở thành kỹ sư máy tính mới dùng được công nghệ. Chỉ cần giữ phần đầu là ý định rõ và phần cuối là kiểm duyệt.",
                "example": "Một câu nói mộc mạc được hệ thống chuyển hóa thành bài viết, học liệu tương tác và đoạn phim ngắn đồng bộ.",
                "application": "Áp dụng chuỗi công cụ miễn phí trên máy cá nhân để bảo toàn dữ liệu và tiết kiệm chi phí dài hạn.",
            },
            {
                "title": "Chương 6: Đóng gói kinh nghiệm sống thành bốn tầng sản phẩm",
                "essence": "Trải nghiệm thật của người ngoài 35 tuổi là tài sản quý khi được sắp xếp rõ ràng theo cấu trúc Bản chất, Ví dụ và Ứng dụng.",
                "example": "Từ quà tặng miễn phí một trang đến sổ tay thực hành, sách điện tử và đồng hành trực tiếp một kèm một.",
                "application": "Mỗi tuần chuyển hóa một chủ đề trọng tâm của nam giới ngoài 35 tuổi thành học liệu thực hành rõ ràng.",
            },
            {
                "title": "Chương 7: Đi chậm một nhịp để đi xa nhiều năm",
                "essence": "Kỷ luật nhỏ lặp lại êm ái có sức mạnh bền hơn những đợt bứt tốc ngắn ngày rồi kiệt sức.",
                "example": "Duy trì một bước dưới mười lăm phút mỗi sáng kết hợp nhật ký biết ơn chín mươi mốt ngày giúp nhịp sống ổn định.",
                "application": "Rà soát tiến độ mỗi sáng Chủ Nhật, giữ bước kiểm duyệt cuối và tiếp tục bồi đắp kho tri thức kiểm chứng.",
            },
        ],
        "meta_text": (
            "TIÊU ĐỀ SÁCH: BẢO DƯỠNG CỖ XE ĐỜI NGƯỜI\n"
            "PHỤ ĐỀ: Bảy nguyên lý Thân – Tâm – Trí và hệ thống làm việc tinh gọn dành cho nam giới ngoài 35 tuổi\n"
            "TÁC GIẢ: DRHAODUONG\n\n"
            "MÔ TẢ GIỚI THIỆU SÁCH:\n"
            "Bạn có thấy sau tuổi 35, lịch làm việc vẫn dày đặc nhưng nguồn năng lượng lại hao hụt nhanh hơn trước? "
            "Cuốn sách này không nói những lý thuyết xa vời. Mình chia sẻ lại bảy nguyên lý giản dị theo cấu trúc "
            "Bản chất, Ví dụ và Ứng dụng để bạn chăm sóc lại cỗ xe đời người trên ba trục Thân, Tâm và Trí. "
            "Từng chương sách giúp bạn ngủ sâu hơn, ưu tiên đúng việc dài hạn, giữ tâm tĩnh như gốc cây qua giông bão "
            "và ứng dụng quy tắc 80–10–10 để xây dựng mô hình làm việc tinh gọn một người.\n\n"
            "BẢY TỪ KHÓA CHỦ ĐỀ:\n"
            "1. bảo dưỡng sức khỏe tự nhiên nam giới ngoài 35 tuổi\n"
            "2. cân bằng thân tâm trí cho người bận rộn\n"
            "3. thói quen buổi sáng và giấc ngủ sâu\n"
            "4. quản lý năng lượng và ưu tiên việc dài hạn\n"
            "5. mô hình làm việc tinh gọn một người\n"
            "6. ứng dụng công nghệ tự động tiết kiệm thời gian\n"
            "7. phát triển bản thân bền bỉ mỗi ngày\n\n"
            "Miễn trừ trách nhiệm y tế: Ấn phẩm này chia sẻ kinh nghiệm sống, thói quen sinh hoạt lành mạnh "
            "và phương pháp tổ chức công việc tinh gọn nhằm mục đích giáo dục và tham khảo cá nhân. "
            "Nội dung không thay thế chẩn đoán hay chỉ định chuyên môn y tế riêng biệt.\n"
        ),
        "files": {
            "cover": "BIA_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_1600x2560_VN_CHUAN.png",
            "html": "EBOOK_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_VN_CHUAN.html",
            "docx": "EBOOK_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_VN_CHUAN.docx",
            "pdf": "EBOOK_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_VN_CHUAN.pdf",
            "epub": "EBOOK_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_VN_CHUAN.epub",
            "meta": "MO_TA_BAO_DUONG_CO_XE_DOI_NGUOI_DRHAODUONG_VN_CHUAN.txt",
        },
    }


def get_en_us_edition() -> Dict:
    return {
        "lang": "en-US",
        "title": "MAINTAINING THE VEHICLE OF LIFE",
        "subtitle": "Seven Body–Mind–Intellect Principles and the 1-1-1 System for Men Over 35",
        "eyebrow": "BODY  ·  MIND  ·  INTELLECT",
        "cover_footer": "US ENGLISH EDITION",
        "author_label": f"Author: {AUTHOR}",
        "toc_title": "Table of Contents",
        "labels": ("Essence: ", "Example: ", "Application: "),
        "disclaimer": (
            "Educational Disclaimer: This publication shares practical lifestyle habits, personal experience, "
            "and lean workflow principles for educational and informational purposes only. "
            "It does not constitute medical advice, clinical diagnosis, or individualized financial counsel."
        ),
        "chapters": [
            {
                "title": "Chapter 1: Start With Three Gauges — Body, Mind, and Intellect",
                "essence": "To go the distance without breaking down, check three gauges before accelerating: physical stamina, inner calm, and mental clarity.",
                "example": "Instead of scrolling your phone the second you wake up, spend sixty seconds drinking warm water, breathing slowly, and rating each gauge from one to ten.",
                "application": "Keep this sixty-second morning check for fourteen consecutive days to catch early signs of an oil lamp running low.",
            },
            {
                "title": "Chapter 2: Protect Deep Sleep and the 24-Hour Rhythm",
                "essence": "Restorative sleep is the quiet oil change that keeps a high-responsibility life running smoothly.",
                "example": "Dock your phone outside the bedroom thirty minutes before 10:30 PM and write down one line of gratitude to help your nervous system downshift naturally.",
                "application": "Anchor a consistent bedtime and wake time, paired with a gentle twenty-minute walk in morning daylight.",
            },
            {
                "title": "Chapter 3: Prioritize Long-Term Value Over Urgent Noise",
                "essence": "Feeling busy all day while standing still happens when urgent messages consume the hours meant for important, long-term foundations.",
                "example": "Reserve thirty quiet morning minutes for strength, family presence, and core learning before opening your inbox.",
                "application": "Every evening, write down the single highest-leverage priority for tomorrow morning so noise never dictates your day.",
            },
            {
                "title": "Chapter 4: Deep Roots Through Every Storm",
                "essence": "With age and experience, your real strength lies in slowing down, choosing wisely, and staying composed when conditions shift.",
                "example": "An old bonsai tree anchored deeply into stone bends gently with strong wind while younger stems snap.",
                "application": "Whenever unexpected news arrives, take three slow, steady breaths before speaking or making a binding decision.",
            },
            {
                "title": "Chapter 5: The 80–10–10 Rule for Lean Automation",
                "essence": "You do not need to become a programmer to benefit from modern automation. Keep the first ten percent for clear intent and the final ten percent for review.",
                "example": "One plain-language idea flows into an article, an interactive lesson, and a short narrated video without repetitive manual formatting.",
                "application": "Use zero-cost local tools on your own computer to retain full ownership of your data and reduce recurring expenses.",
            },
            {
                "title": "Chapter 6: Package Lived Experience Into Four Value Tiers",
                "essence": "Real-world wisdom earned after age 35 becomes a durable digital asset when structured clearly into Essence, Example, and Application.",
                "example": "Offer a simple one-page free guide, followed by a practical workbook, a commercial digital book, and direct one-on-one advisory.",
                "application": "Turn one recurring challenge of men over 35 into a polished, non-overwriting resource every single week.",
            },
            {
                "title": "Chapter 7: Slow Down One Beat to Travel Far for Decades",
                "essence": "Small, calm habits repeated consistently outperform exhausting short-term sprints every time.",
                "example": "Committing to one fifteen-minute morning habit alongside a ninety-one-day gratitude log stabilizes energy across demanding seasons.",
                "application": "Review your momentum every Sunday morning, keep human review in the loop, and keep enriching your verified knowledge library.",
            },
        ],
        "meta_text": (
            "BOOK TITLE: MAINTAINING THE VEHICLE OF LIFE\n"
            "SUBTITLE: Seven Body-Mind-Intellect Principles and the 1-1-1 System for Men Over 35\n"
            "AUTHOR: DRHAODUONG\n\n"
            "AMAZON KDP & GUMROAD DESCRIPTION:\n"
            "Do you find that after age 35, your calendar stays full while your energy reserves drain faster than they used to? "
            "This book skips abstract theory. Organized around Essence, Example, and Application, it offers seven grounded principles "
            "to maintain the vehicle of life across Body, Mind, and Intellect. Each concise chapter helps you protect deep sleep, "
            "focus on long-term priorities over urgent noise, stay steady through pressure, and apply the 80-10-10 rule to build "
            "a lean one-person digital workflow.\n\n"
            "SEVEN AMAZON KDP KEYWORDS:\n"
            "1. executive vitality and daily habits for men over 35\n"
            "2. deep sleep and circadian rhythm guide\n"
            "3. body mind intellect balance workbook\n"
            "4. lean one person business systems\n"
            "5. calm leadership under pressure\n"
            "6. practical automation for busy professionals\n"
            "7. sustainable energy and morning routines\n\n"
            "Educational Disclaimer: This publication shares practical lifestyle habits, personal experience, "
            "and lean workflow principles for educational and informational purposes only. "
            "It does not constitute medical advice, clinical diagnosis, or individualized financial counsel.\n"
        ),
        "files": {
            "cover": "COVER_MAINTAINING_THE_VEHICLE_OF_LIFE_DRHAODUONG_1600x2560_EN_US_CHUAN.png",
            "html": "EBOOK_MAINTAINING_THE_VEHICLE_OF_LIFE_DRHAODUONG_EN_US_CHUAN.html",
            "docx": "EBOOK_MAINTAINING_THE_VEHICLE_OF_LIFE_DRHAODUONG_EN_US_CHUAN.docx",
            "pdf": "EBOOK_MAINTAINING_THE_VEHICLE_OF_LIFE_DRHAODUONG_EN_US_CHUAN.pdf",
            "epub": "EBOOK_MAINTAINING_THE_VEHICLE_OF_LIFE_DRHAODUONG_EN_US_CHUAN.epub",
            "meta": "METADATA_AMAZON_KDP_MAINTAINING_THE_VEHICLE_OF_LIFE_EN_US_CHUAN.txt",
        },
    }


def load_real_portrait() -> Image.Image:
    if PORTRAIT_NOBG.exists():
        return Image.open(PORTRAIT_NOBG).convert("RGBA")
    if PORTRAIT_ORIG.exists():
        return Image.open(PORTRAIT_ORIG).convert("RGBA")
    raise FileNotFoundError(f"Không tìm thấy ảnh chân dung gốc tại {PORTRAIT_NOBG} hoặc {PORTRAIT_ORIG}")


def make_quiet_luxury_bg(w: int, h: int) -> Image.Image:
    y = np.linspace(0.0, 1.0, h)[:, None]
    x = np.linspace(0.0, 1.0, w)[None, :]
    dist2 = ((x - 0.5) / 0.48) ** 2 + ((y - 0.50) / 0.36) ** 2
    glow = np.exp(-dist2 * 1.45)
    gold_dist2 = ((x - 0.5) / 0.42) ** 2 + ((y - 0.47) / 0.24) ** 2
    gold_glow = np.exp(-gold_dist2 * 1.8) * 0.22

    r = np.clip(15 + 19 * glow + 195 * gold_glow - 6 * y, 0, 255)
    g = np.clip(23 + 25 * glow + 150 * gold_glow - 8 * y, 0, 255)
    b = np.clip(42 + 34 * glow + 35 * gold_glow - 12 * y, 0, 255)
    arr = np.stack([r, g, b], axis=-1).astype(np.uint8)
    bg = Image.fromarray(arr).convert("RGBA")

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    cx, cy = w // 2, 1340
    od.ellipse([cx - 560, cy - 560, cx + 560, cy + 560], outline=(212, 175, 55, 65), width=4)
    od.ellipse([cx - 485, cy - 485, cx + 485, cy + 485], outline=(250, 249, 246, 38), width=2)
    od.ellipse([cx - 640, cy - 640, cx + 640, cy + 640], outline=(212, 175, 55, 30), width=2)
    od.line([(160, 1340), (310, 1340)], fill=(212, 175, 55, 70), width=2)
    od.line([(w - 310, 1340), (w - 160, 1340)], fill=(212, 175, 55, 70), width=2)
    return Image.alpha_composite(bg, overlay)


def write_cover_png(ed: Dict, out_path: Path) -> None:
    w, h = 1600, 2560
    canvas = make_quiet_luxury_bg(w, h)

    portrait = load_real_portrait()
    target_h = 1520
    scale = target_h / float(portrait.height)
    target_w = int(round(portrait.width * scale))
    portrait_rs = portrait.resize((target_w, target_h), Image.Resampling.LANCZOS)

    r_ch, g_ch, b_ch, a_ch = portrait_rs.split()
    a_eroded = a_ch.filter(ImageFilter.MinFilter(3))

    a_np = np.array(a_eroded, dtype=np.float32)
    tail_h = 260
    tail_ramp = np.linspace(1.0, 0.0, tail_h) ** 1.35
    a_np[-tail_h:, :] *= tail_ramp[:, None]
    a_soft = Image.fromarray(np.clip(a_np, 0, 255).astype(np.uint8))
    portrait_clean = Image.merge("RGBA", (r_ch, g_ch, b_ch, a_soft))

    px = (w - target_w) // 2
    py = 735

    shadow_alpha = a_soft.filter(ImageFilter.GaussianBlur(28))
    shadow_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow_tint = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 115))
    shadow_layer.paste(shadow_tint, (px + 10, py + 18), shadow_alpha)
    canvas = Image.alpha_composite(canvas, shadow_layer)
    canvas.paste(portrait_clean, (px, py), portrait_clean)

    fade_h = 460
    fade_arr = np.zeros((h, w, 4), dtype=np.uint8)
    ramp = np.linspace(0.0, 1.0, fade_h) ** 1.5
    fade_arr[h - fade_h:, :, 0] = 15
    fade_arr[h - fade_h:, :, 1] = 23
    fade_arr[h - fade_h:, :, 2] = 42
    fade_arr[h - fade_h:, :, 3] = np.clip(ramp[:, None] * 210, 0, 255).astype(np.uint8)
    canvas = Image.alpha_composite(canvas, Image.fromarray(fade_arr))

    draw = ImageDraw.Draw(canvas)
    gold = (212, 175, 55, 255)
    ivory = (250, 249, 246, 255)
    shadow_col = (5, 9, 18, 210)

    draw.rectangle([58, 58, w - 58, h - 58], outline=gold, width=7)
    draw.rectangle([82, 82, w - 82, h - 82], outline=(250, 249, 246, 110), width=2)

    f_eyebrow = ImageFont.truetype(FONT_SANS_BOLD, 34)
    f_title = ImageFont.truetype(FONT_SERIF_BOLD, 102)
    f_sub = ImageFont.truetype(FONT_SANS, 43)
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

    draw_centered_wrap(ed["eyebrow"], f_eyebrow, 148, 46, gold)
    draw.line([(540, 214), (w - 540, 214)], fill=gold, width=4)
    y_after_title = draw_centered_wrap(ed["title"], f_title, 260, 118, gold, max_w=1340, drop_shadow=True)
    draw.line([(610, y_after_title + 16), (w - 610, y_after_title + 16)], fill=(250, 249, 246, 170), width=3)
    draw_centered_wrap(ed["subtitle"], f_sub, y_after_title + 48, 58, ivory, max_w=1260, drop_shadow=True)

    draw.line([(460, 2215), (w - 460, 2215)], fill=gold, width=4)
    draw_centered_wrap(AUTHOR, f_auth, 2258, 86, gold, drop_shadow=True)
    draw_centered_wrap(ed["cover_footer"], f_foot, 2368, 40, ivory)

    meta = PngInfo()
    meta.add_text("DRHAODUONG_FONT_TTF", FONT_SERIF_BOLD)
    meta.add_text("DRHAODUONG_TEXT_OVERFLOW", "False")
    meta.add_text("DRHAODUONG_COVER_TEXT", nfc(f"{ed['eyebrow']}\n{ed['title']}\n{ed['subtitle']}\n{AUTHOR}\n{ed['cover_footer']}"))
    meta.add_text("Author", AUTHOR)
    canvas.convert("RGB").save(out_path, "PNG", pnginfo=meta, optimize=True)


def write_html(ed: Dict, cover_png: Path, out_path: Path) -> None:
    cover_b64 = base64.b64encode(cover_png.read_bytes()).decode("ascii")
    lbl_e, lbl_x, lbl_a = ed["labels"]
    parts = []
    for ch in ed["chapters"]:
        parts.append(
            f"<section class='ch'><h2>{html.escape(nfc(ch['title']))}</h2>"
            f"<p><strong>{html.escape(nfc(lbl_e))}</strong>{html.escape(nfc(ch['essence']))}</p>"
            f"<p><strong>{html.escape(nfc(lbl_x))}</strong>{html.escape(nfc(ch['example']))}</p>"
            f"<p><strong>{html.escape(nfc(lbl_a))}</strong>{html.escape(nfc(ch['application']))}</p></section>"
        )
    footer_txt = f"Tác giả duy nhất: {AUTHOR}" if ed["lang"] == "vi" else f"Sole Author: {AUTHOR}"
    doc = f"""<!DOCTYPE html>
<html lang="{ed['lang']}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{html.escape(nfc(ed['title']))} — {AUTHOR}</title>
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
  <img src="data:image/png;base64,{cover_b64}" alt="{html.escape(nfc(ed['title']))} — {AUTHOR}">
</div>
{''.join(parts)}
<div class="disclaimer">{html.escape(nfc(ed['disclaimer']))}</div>
<footer>{footer_txt}</footer>
</body>
</html>"""
    out_path.write_text(nfc(doc), encoding="utf-8")


def write_docx(ed: Dict, cover_png: Path, out_path: Path) -> None:
    d = Document()
    p_img = d.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.add_run().add_picture(str(cover_png), width=Inches(5.0))
    d.add_page_break()

    h = d.add_heading(nfc(ed["title"]), level=0)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in h.runs:
        run.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    p_sub = d.add_paragraph(nfc(ed["subtitle"]))
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.runs[0].italic = True
    p_auth = d.add_paragraph(nfc(ed["author_label"]))
    p_auth.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_auth.runs[0].bold = True
    d.add_page_break()

    lbl_e, lbl_x, lbl_a = ed["labels"]
    for ch in ed["chapters"]:
        d.add_heading(nfc(ch["title"]), level=1)
        for lbl, key in [(lbl_e, "essence"), (lbl_x, "example"), (lbl_a, "application")]:
            para = d.add_paragraph()
            r1 = para.add_run(nfc(lbl))
            r1.bold = True
            r1.font.size = Pt(11)
            r2 = para.add_run(nfc(ch[key]))
            r2.font.size = Pt(11)

    d.add_page_break()
    pd = d.add_paragraph(nfc(ed["disclaimer"]))
    pd.runs[0].italic = True
    d.save(str(out_path))


def write_pdf(ed: Dict, cover_png: Path, out_path: Path) -> None:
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
    cover_img = RLImage(str(cover_png), width=4.65 * inch, height=7.44 * inch)
    cover_img.hAlign = "CENTER"
    story = [
        cover_img,
        PageBreak(),
        Spacer(1, 1.5 * inch),
        Paragraph(html.escape(nfc(ed["title"])), s_title),
        Paragraph(html.escape(nfc(ed["subtitle"])), s_sub),
        Paragraph(html.escape(nfc(ed["author_label"])), ParagraphStyle("Auth", fontName="VNSerifBold", fontSize=13, leading=18, textColor="#9A7209", alignment=1)),
        PageBreak(),
    ]
    lbl_e, lbl_x, lbl_a = ed["labels"]
    for ch in ed["chapters"]:
        story.append(Paragraph(html.escape(nfc(ch["title"])), s_h2))
        story.append(Paragraph(f"<b>{html.escape(nfc(lbl_e))}</b>{html.escape(nfc(ch['essence']))}", s_body))
        story.append(Paragraph(f"<b>{html.escape(nfc(lbl_x))}</b>{html.escape(nfc(ch['example']))}", s_body))
        story.append(Paragraph(f"<b>{html.escape(nfc(lbl_a))}</b>{html.escape(nfc(ch['application']))}", s_body))
        story.append(Spacer(1, 8))

    story.append(Spacer(1, 16))
    story.append(Paragraph(html.escape(nfc(ed["disclaimer"])), s_disc))
    doc.build(story)


def write_epub(ed: Dict, cover_png: Path, out_path: Path) -> None:
    book_id = f"urn:uuid:{uuid.uuid4()}"
    nav_items = "\n".join(
        f"<li><a href='ch{i}.xhtml'>{html.escape(nfc(ch['title']))}</a></li>"
        for i, ch in enumerate(ed["chapters"], 1)
    )
    manifest_ch = "\n".join(
        f"<item id='ch{i}' href='ch{i}.xhtml' media-type='application/xhtml+xml'/>"
        for i in range(1, len(ed["chapters"]) + 1)
    )
    spine_ch = "\n".join(f"<itemref idref='ch{i}'/>" for i in range(1, len(ed["chapters"]) + 1))
    lbl_e, lbl_x, lbl_a = ed["labels"]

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
        f'<dc:title>{html.escape(nfc(ed["title"]))}</dc:title>'
        f'<dc:creator>{AUTHOR}</dc:creator>'
        f'<dc:language>{ed["lang"]}</dc:language>'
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
        f'<html xmlns="http://www.w3.org/1999/xhtml" lang="{ed["lang"]}">'
        f'<head><meta charset="UTF-8"/><title>{html.escape(nfc(ed["title"]))}</title></head>'
        f'<body style="margin:0;padding:0;text-align:center;background:#0F172A;">'
        f'<img src="cover.png" alt="{html.escape(nfc(ed["title"]))}" style="max-width:100%;height:auto;object-fit:contain;"/>'
        '</body></html>'
    )
    nav_xhtml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        f'<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="{ed["lang"]}">'
        f'<head><meta charset="UTF-8"/><title>{html.escape(nfc(ed["toc_title"]))}</title></head>'
        f'<body><nav epub:type="toc"><h1>{html.escape(nfc(ed["toc_title"]))}</h1><ol>{nav_items}</ol></nav></body></html>'
    )

    with zipfile.ZipFile(out_path, "w") as zf:
        zf.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        zf.writestr("META-INF/container.xml", container_xml)
        zf.writestr("OEBPS/content.opf", content_opf)
        zf.writestr("OEBPS/cover.png", cover_png.read_bytes())
        zf.writestr("OEBPS/cover.xhtml", nfc(cover_xhtml))
        zf.writestr("OEBPS/nav.xhtml", nfc(nav_xhtml))
        for i, ch in enumerate(ed["chapters"], 1):
            body = (
                '<?xml version="1.0" encoding="UTF-8"?>'
                f'<html xmlns="http://www.w3.org/1999/xhtml" lang="{ed["lang"]}">'
                f'<head><meta charset="UTF-8"/><title>{html.escape(nfc(ch["title"]))}</title></head>'
                f'<body><h2>{html.escape(nfc(ch["title"]))}</h2>'
                f'<p><strong>{html.escape(nfc(lbl_e))}</strong>{html.escape(nfc(ch["essence"]))}</p>'
                f'<p><strong>{html.escape(nfc(lbl_x))}</strong>{html.escape(nfc(ch["example"]))}</p>'
                f'<p><strong>{html.escape(nfc(lbl_a))}</strong>{html.escape(nfc(ch["application"]))}</p>'
                + (f'<p><em>{html.escape(nfc(ed["disclaimer"]))}</em></p>' if i == len(ed["chapters"]) else "")
                + '</body></html>'
            )
            zf.writestr(f"OEBPS/ch{i}.xhtml", nfc(body))


def build_edition(ed: Dict) -> List[Path]:
    f = ed["files"]
    p_cover = OUT_DIR / f["cover"]
    p_html = OUT_DIR / f["html"]
    p_docx = OUT_DIR / f["docx"]
    p_pdf = OUT_DIR / f["pdf"]
    p_epub = OUT_DIR / f["epub"]
    p_meta = OUT_DIR / f["meta"]

    write_cover_png(ed, p_cover)
    write_html(ed, p_cover, p_html)
    write_docx(ed, p_cover, p_docx)
    write_pdf(ed, p_cover, p_pdf)
    write_epub(ed, p_cover, p_epub)
    p_meta.write_text(nfc(ed["meta_text"]), encoding="utf-8")
    return [p_cover, p_html, p_docx, p_pdf, p_epub, p_meta]


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    all_outputs: List[Path] = []

    print("=== XUẤT 02 BẢN ĐƠN NGỮ THUẦN KHIẾT ĐỘC LẬP (_VN_CHUAN & _EN_US_CHUAN) ===")
    for ed in (get_vn_edition(), get_en_us_edition()):
        outs = build_edition(ed)
        all_outputs.extend(outs)
        print(f"--- [{ed['lang']}] {ed['title']} ---")
        for p in outs:
            print(f"  [OK] {p.name} ({p.stat().st_size:,} bytes)")

    try:
        sys.path.insert(0, str(ROOT_DIR / "scripts"))
        from sync_daily_report_d import mirror_files
        copied = mirror_files(all_outputs)
        print(f"[D:] Đã sao chép {len(copied)} tệp vào D:\\BAO_CAO_HANG_NGAY\\{dt.datetime.now().strftime('%Y-%m-%d')}")
    except Exception as exc:
        print(f"[WARN] Bỏ qua đồng bộ ổ D: {exc}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
