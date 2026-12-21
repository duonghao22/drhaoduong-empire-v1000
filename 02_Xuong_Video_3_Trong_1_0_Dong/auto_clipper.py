# -*- coding: utf-8 -*-
"""
DRHAODUONG Empire V1000 — Auto-Clipper Cắt Highlight Từ Video Dài (0 Đồng)
- Dán 1 đường dẫn YouTube (--url) hoặc tệp MP4 cục bộ (--file).
- Tự trích xuất phụ đề (yt-dlp), chấm điểm đoạn đắt giá nhất theo từ khóa Thân – Tâm – Trí.
- Xuất chuỗi video dọc 9:16 (1080x1920) kèm thanh tiêu đề nổi bật chuẩn Quiet Luxury.
- Hỗ trợ --self-test để kiểm tra nhanh không cần kết nối mạng.
"""
import argparse
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path
from typing import List, Tuple

from PIL import Image, ImageDraw, ImageFont

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

BASE_DIR = Path(__file__).resolve().parent
CLIP_DIR = BASE_DIR / "output" / "clips"
CLIP_DIR.mkdir(parents=True, exist_ok=True)

KEYWORDS = [
    "bản chất", "bài học", "ví dụ", "ứng dụng", "giấc ngủ", "sức bền", "thói quen",
    "tĩnh tại", "tâm trí", "giá trị", "quan trọng", "kinh nghiệm", "tập trung",
    "hệ thống", "cuộc đời", "năng lượng", "biết ơn", "kiên nhẫn",
]

FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
GOLD = (212, 175, 55)
EMERALD = (16, 185, 129)


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text or "")


def get_ffmpeg() -> str:
    found = shutil.which("ffmpeg")
    if found:
        return found
    candidate = Path(r"C:\ffmpeg\bin\ffmpeg.exe")
    if candidate.exists():
        return str(candidate)
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def parse_timestamp(ts: str) -> float:
    ts = ts.strip().replace(",", ".")
    parts = ts.split(":")
    if len(parts) == 3:
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
    if len(parts) == 2:
        return int(parts[0]) * 60 + float(parts[1])
    return 0.0


def parse_vtt_or_srt(sub_path: Path) -> List[Tuple[float, float, str]]:
    raw = sub_path.read_text(encoding="utf-8", errors="replace")
    blocks = re.split(r"\r?\n\r?\n", raw)
    entries: List[Tuple[float, float, str]] = []
    time_re = re.compile(r"(\d{1,2}:\d{2}:\d{2}[.,]\d{3}|\d{2}:\d{2}[.,]\d{3})\s*-->\s*(\d{1,2}:\d{2}:\d{2}[.,]\d{3}|\d{2}:\d{2}[.,]\d{3})")
    for b in blocks:
        m = time_re.search(b)
        if not m:
            continue
        start = parse_timestamp(m.group(1))
        end = parse_timestamp(m.group(2))
        text_lines = [ln.strip() for ln in b[m.end():].splitlines() if ln.strip()]
        txt = re.sub(r"<[^>]+>", "", " ".join(text_lines))
        if txt:
            entries.append((start, end, nfc(txt)))
    return entries


def score_highlights(entries: List[Tuple[float, float, str]], window_sec: float = 45.0, max_clips: int = 3) -> List[Tuple[float, float, str]]:
    if not entries:
        return []
    scored = []
    for i, (st, _, _) in enumerate(entries):
        en = st + window_sec
        chunk = " ".join(t for s, e, t in entries[i:] if s <= en)
        low = chunk.lower()
        score = sum(low.count(kw) * 3 for kw in KEYWORDS) + min(len(chunk) // 80, 5)
        headline = chunk[:72].rsplit(" ", 1)[0] + "..." if len(chunk) > 72 else chunk
        scored.append((score, st, en, nfc(headline)))

    scored.sort(key=lambda x: x[0], reverse=True)
    picked: List[Tuple[float, float, str]] = []
    for _, st, en, head in scored:
        if any(not (en < p_st or st > p_en) for p_st, p_en, _ in picked):
            continue
        picked.append((st, en, head))
        if len(picked) >= max_clips:
            break
    return sorted(picked, key=lambda x: x[0])


def make_header_overlay(headline: str, out_png: Path) -> Path:
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([60, 110, 1020, 290], radius=24, fill=(11, 17, 32, 225), outline=GOLD, width=3)
    f_tag = ImageFont.truetype(FONT_BOLD, 28)
    f_head = ImageFont.truetype(FONT_BOLD, 34)
    draw.text((92, 134), nfc("DRHAODUONG · ĐIỂM NHẤN CHỌN LỌC"), font=f_tag, fill=EMERALD)
    draw.text((92, 184), nfc(headline[:52]), font=f_head, fill=(248, 250, 252))
    img.save(out_png, "PNG")
    return out_png


def export_vertical_clip(ffmpeg_bin: str, src_video: Path, start: float, end: float, headline: str, out_mp4: Path) -> Path:
    overlay = out_mp4.with_suffix(".overlay.png")
    make_header_overlay(headline, overlay)
    dur = max(5.0, end - start)
    cmd = [
        ffmpeg_bin, "-y",
        "-ss", f"{start:.2f}", "-t", f"{dur:.2f}", "-i", str(src_video),
        "-i", str(overlay),
        "-filter_complex",
        "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920[bg];[bg][1:v]overlay=0:0[v]",
        "-map", "[v]", "-map", "0:a?",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    overlay.unlink(missing_ok=True)
    return out_mp4


def download_with_ytdlp(url: str) -> Tuple[Path, Path]:
    import yt_dlp
    ydl_opts = {
        "outtmpl": str(CLIP_DIR / "src_%(id)s.%(ext)s"),
        "format": "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "writesubtitles": True,
        "writeautomaticsub": True,
        "subtitleslangs": ["vi", "en"],
        "subtitlesformat": "vtt",
        "quiet": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        vid_id = info.get("id", "video")
        video_files = list(CLIP_DIR.glob(f"src_{vid_id}.mp4"))
        sub_files = list(CLIP_DIR.glob(f"src_{vid_id}*.vtt"))
        if not video_files:
            raise FileNotFoundError("Không tìm thấy tệp video đã tải.")
        return video_files[0], (sub_files[0] if sub_files else Path())


def main() -> int:
    parser = argparse.ArgumentParser(description="DRHAODUONG Auto-Clipper V1000")
    parser.add_argument("--url", help="Đường dẫn YouTube dài")
    parser.add_argument("--file", help="Đường dẫn tệp MP4 cục bộ")
    parser.add_argument("--sub", help="Tệp phụ đề .vtt / .srt tùy chọn")
    parser.add_argument("--max-clips", type=int, default=3)
    parser.add_argument("--self-test", action="store_true", help="Kiểm tra nhanh bộ chấm điểm và tạo overlay")
    args = parser.parse_args()

    ffmpeg_bin = get_ffmpeg()
    if args.self_test:
        sample = [
            (0.0, 20.0, "Hôm nay mình chia sẻ bản chất của giấc ngủ sâu và sức bền tuổi trung niên."),
            (45.0, 90.0, "Ví dụ thực tế từ thói quen biết ơn và giữ tâm trí tĩnh tại mỗi sáng."),
        ]
        picks = score_highlights(sample, window_sec=30.0, max_clips=2)
        test_ov = CLIP_DIR / "temp_selftest_overlay.png"
        make_header_overlay(picks[0][2], test_ov)
        ok = test_ov.exists() and test_ov.stat().st_size > 1000
        test_ov.unlink(missing_ok=True)
        print(f"[SELF-TEST] FFmpeg={ffmpeg_bin} | Highlight picks={len(picks)} | Overlay={'OK' if ok else 'FAIL'}")
        return 0 if ok else 1

    if args.url:
        src_video, sub_file = download_with_ytdlp(args.url)
    elif args.file:
        src_video = Path(args.file)
        sub_file = Path(args.sub) if args.sub else Path()
    else:
        print("Sử dụng: python auto_clipper.py --url <YouTubeURL> | --file <video.mp4> | --self-test")
        return 0

    if sub_file and sub_file.exists():
        entries = parse_vtt_or_srt(sub_file)
        picks = score_highlights(entries, max_clips=args.max_clips)
    else:
        picks = [(0.0, 45.0, "Điểm nhấn chọn lọc — DRHAODUONG")]

    for i, (st, en, head) in enumerate(picks, 1):
        out_mp4 = CLIP_DIR / f"highlight_{i:02d}_{src_video.stem}.mp4"
        export_vertical_clip(ffmpeg_bin, src_video, st, en, head, out_mp4)
        print(f"[OK] Clip {i}: {out_mp4} ({st:.1f}s -> {en:.1f}s)")
        try:
            sys.path.insert(0, str(BASE_DIR.parent / "scripts"))
            from sync_daily_report_d import mirror_files
            mirror_files([out_mp4])
        except Exception:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
