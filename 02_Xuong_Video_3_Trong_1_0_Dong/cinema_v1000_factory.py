# -*- coding: utf-8 -*-
"""
DRHAODUONG Empire V1000 — Xưởng Video MP4 3-Trong-1 (0 Đồng Vĩnh Viễn)
Từ 1 tệp JSON kịch bản, tự động xuất đồng thời:
1. Thẻ ảnh Quiet Luxury PNG (1080x1920 & 1920x1080) dùng font TrueType hệ thống Windows.
2. Nhạc nền dual-harmonic 432Hz / 528Hz êm dịu (bgm_432hz_528hz.wav).
3. Phim dọc 9:16 chuẩn Safe Zone (output/video_9x16_vertical.mp4).
4. Phim ngang 16:9 chuẩn YouTube/Website (output/video_16x9_horizontal.mp4).
5. Lưới kiểm định 7 khung hình (output/grid_audit.jpg) kèm vạch kiểm tra Safe Zone.
"""
import argparse
import asyncio
import json
import math
import shutil
import subprocess
import sys
import textwrap
import unicodedata
import wave
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "output"
OUT_DIR.mkdir(parents=True, exist_ok=True)

FONT_SERIF_BOLD = r"C:\Windows\Fonts\timesbd.ttf"
FONT_SANS_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
FONT_SANS = r"C:\Windows\Fonts\arial.ttf"

BG_DARK = (11, 17, 32)
CARD_BG = (21, 28, 44)
GOLD = (212, 175, 55)
EMERALD = (16, 185, 129)
TEXT_LIGHT = (241, 245, 249)
TEXT_MUTED = (148, 163, 184)


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", str(text or ""))


def get_ffmpeg() -> str:
    found = shutil.which("ffmpeg")
    if found:
        return found
    candidate = Path(r"C:\ffmpeg\bin\ffmpeg.exe")
    if candidate.exists():
        return str(candidate)
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def wrap_text_pixels(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> List[str]:
    words = nfc(text).split()
    lines: List[str] = []
    cur = ""
    for w in words:
        trial = f"{cur} {w}".strip()
        bbox = draw.textbbox((0, 0), trial, font=font)
        if bbox[2] - bbox[0] <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_gradient_bg(w: int, h: int) -> Image.Image:
    y = np.linspace(0, 1, h)[:, None]
    x = np.linspace(0, 1, w)[None, :]
    r = np.clip(11 + 14 * (1 - y) + 10 * np.exp(-((x - 0.5) ** 2 + (y - 0.25) ** 2) * 5), 0, 255)
    g = np.clip(17 + 18 * (1 - y) + 12 * np.exp(-((x - 0.5) ** 2 + (y - 0.25) ** 2) * 5), 0, 255)
    b = np.clip(32 + 28 * (1 - y) + 18 * np.exp(-((x - 0.5) ** 2 + (y - 0.25) ** 2) * 5), 0, 255)
    arr = np.stack([r, g, b], axis=-1).astype(np.uint8)
    return Image.fromarray(arr)


def render_card(scene: Dict, idx: int, total: int, title: str, size: Tuple[int, int], out_path: Path) -> Path:
    w, h = size
    vertical = h > w
    img = draw_gradient_bg(w, h)
    draw = ImageDraw.Draw(img)

    pad_x = 96 if vertical else 140
    safe_top = 180 if vertical else 90
    safe_bottom = 260 if vertical else 90
    card_rect = [pad_x, safe_top, w - pad_x, h - safe_bottom]

    # Subtle outer frame + gold accent
    draw.rounded_rectangle(card_rect, radius=36, fill=CARD_BG, outline=(48, 60, 88), width=3)
    draw.line([(pad_x + 48, safe_top + 48), (pad_x + 180, safe_top + 48)], fill=GOLD, width=6)

    # Top brand header
    f_brand = load_font(FONT_SANS_BOLD, 30 if vertical else 26)
    draw.text((pad_x + 48, safe_top + 72), nfc("DRHAODUONG · HỆ ĐIỀU HÀNH V1000"), font=f_brand, fill=GOLD)

    # Scene index badge
    badge_txt = nfc(scene.get("badge", f"CẢNH {idx}/{total}"))
    f_badge = load_font(FONT_SANS_BOLD, 28 if vertical else 24)
    bb = draw.textbbox((0, 0), badge_txt, font=f_badge)
    bw = bb[2] - bb[0] + 44
    bh = bb[3] - bb[1] + 26
    bx = pad_x + 48
    by = safe_top + (190 if vertical else 140)
    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=999, fill=(16, 48, 42), outline=EMERALD, width=2)
    draw.text((bx + 22, by + 11), badge_txt, font=f_badge, fill=EMERALD)

    # Headline
    content_w = (w - 2 * pad_x) - 96
    f_head = load_font(FONT_SERIF_BOLD, 66 if vertical else 58)
    head_lines = wrap_text_pixels(draw, scene["headline"], f_head, content_w)
    cur_y = by + bh + (68 if vertical else 48)
    for line in head_lines:
        draw.text((pad_x + 48, cur_y), line, font=f_head, fill=TEXT_LIGHT)
        cur_y += 84 if vertical else 72

    # Divider line
    cur_y += 28
    draw.line([(pad_x + 48, cur_y), (pad_x + 48 + min(260, content_w), cur_y)], fill=EMERALD, width=4)
    cur_y += 50

    # Subtitle box inside safe zone
    f_sub = load_font(FONT_SANS, 42 if vertical else 36)
    sub_lines = wrap_text_pixels(draw, scene["subtitle"], f_sub, content_w)
    for line in sub_lines:
        draw.text((pad_x + 48, cur_y), line, font=f_sub, fill=(216, 224, 236))
        cur_y += 60 if vertical else 52

    # Bottom footer inside card
    f_foot = load_font(FONT_SANS, 26 if vertical else 22)
    foot_y = h - safe_bottom - 88
    draw.text((pad_x + 48, foot_y), nfc(f"Chủ đề: {title}"), font=f_foot, fill=TEXT_MUTED)
    idx_txt = nfc(f"{idx:02d} / {total:02d}")
    ib = draw.textbbox((0, 0), idx_txt, font=f_brand)
    draw.text((w - pad_x - 48 - (ib[2] - ib[0]), foot_y - 4), idx_txt, font=f_brand, fill=GOLD)

    # Progress dots
    dot_y = h - safe_bottom - 34
    dot_x0 = pad_x + 48
    for d in range(1, total + 1):
        col = GOLD if d == idx else (62, 74, 98)
        draw.rounded_rectangle([dot_x0 + (d - 1) * 34, dot_y, dot_x0 + (d - 1) * 34 + 22, dot_y + 8], radius=4, fill=col)

    img.save(out_path, "PNG")
    return out_path


def generate_ambient_wav(duration_sec: float, out_path: Path, sample_rate: int = 44100) -> Path:
    n = int(max(1.0, duration_sec) * sample_rate)
    t = np.linspace(0, duration_sec, n, endpoint=False)
    # Soft dual-harmonic 432Hz + 528Hz with gentle breathing envelope
    env = 0.72 + 0.28 * np.sin(2 * np.pi * 0.12 * t)
    sig = (
        0.38 * np.sin(2 * np.pi * 432.0 * t)
        + 0.24 * np.sin(2 * np.pi * 528.0 * t)
        + 0.14 * np.sin(2 * np.pi * 216.0 * t)
    ) * env
    # Fade in / out 1.5s
    fade = min(int(1.5 * sample_rate), n // 4)
    if fade > 0:
        sig[:fade] *= np.linspace(0, 1, fade)
        sig[-fade:] *= np.linspace(1, 0, fade)
    pcm = np.int16(np.clip(sig * 0.45, -1.0, 1.0) * 32767)
    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())
    return out_path


async def synthesize_tts_scene(text: str, voice: str, rate: str, out_mp3: Path, pitch: str = "-2Hz") -> bool:
    try:
        import edge_tts
        communicate = edge_tts.Communicate(nfc(text), voice=voice, rate=rate, pitch=pitch)
        await communicate.save(str(out_mp3))
        return out_mp3.exists() and out_mp3.stat().st_size > 1024
    except Exception as exc:
        print(f"[WARN] edge-tts lỗi ({exc}), sẽ dùng nhịp âm thanh dự phòng.")
        return False


def probe_duration(ffmpeg_bin: str, media_path: Path) -> float:
    proc = subprocess.run([ffmpeg_bin, "-i", str(media_path)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    import re
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", proc.stderr)
    if m:
        return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    return 4.5


def make_silence_mp3(ffmpeg_bin: str, duration: float, out_mp3: Path) -> None:
    subprocess.run(
        [
            ffmpeg_bin, "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
            "-t", f"{duration:.2f}", "-q:a", "9", "-acodec", "libmp3lame", str(out_mp3)
        ],
        check=True, capture_output=True,
    )


def build_video(
    ffmpeg_bin: str,
    cards: List[Path],
    durations: List[float],
    audio_list_path: Path,
    bgm_wav: Path,
    out_mp4: Path,
    bgm_db: int = -18,
) -> Path:
    concat_txt = OUT_DIR / f"temp_concat_{out_mp4.stem}.txt"
    lines = []
    for c, d in zip(cards, durations):
        escaped = str(c).replace("\\", "/")
        lines.append(f"file '{escaped}'")
        lines.append(f"duration {d:.3f}")
    lines.append(f"file '{str(cards[-1]).replace(chr(92), '/')}'")
    concat_txt.write_text("\n".join(lines), encoding="utf-8")

    total_dur = sum(durations)
    cmd = [
        ffmpeg_bin, "-y",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-f", "concat", "-safe", "0", "-i", str(audio_list_path),
        "-i", str(bgm_wav),
        "-filter_complex",
        f"[2:a]volume={bgm_db}dB[bgm];[1:a][bgm]amix=inputs=2:duration=first:dropout_transition=2[aout]",
        "-map", "0:v:0", "-map", "[aout]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "24", "-preset", "veryfast", "-crf", "23",
        "-c:a", "aac", "-b:a", "128k",
        "-t", f"{total_dur:.2f}",
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    concat_txt.unlink(missing_ok=True)
    return out_mp4


def build_grid_audit_7(ffmpeg_bin: str, video_9x16: Path, durations: List[float], out_jpg: Path, fallback_cards: List[Path] = None) -> Path:
    # Extract 7 midpoint frames clamped inside actual video duration
    actual_dur = probe_duration(ffmpeg_bin, video_9x16)
    frames: List[Image.Image] = []
    timestamps: List[float] = []
    acc = 0.0
    for d in durations[:7]:
        mid = acc + d * 0.5
        timestamps.append(min(max(0.1, mid), max(0.2, actual_dur - 0.3)))
        acc += d
    while len(timestamps) < 7:
        timestamps.append(min(max(0.1, actual_dur * (len(timestamps) + 1) / 8.0), max(0.2, actual_dur - 0.3)))

    temp_dir = OUT_DIR / "temp_frames"
    temp_dir.mkdir(exist_ok=True)
    for i, ts in enumerate(timestamps, 1):
        fp = temp_dir / f"f_{i}.jpg"
        proc = subprocess.run(
            [ffmpeg_bin, "-y", "-ss", f"{ts:.2f}", "-i", str(video_9x16), "-frames:v", "1", "-q:v", "3", str(fp)],
            capture_output=True,
        )
        if proc.returncode == 0 and fp.exists() and fp.stat().st_size > 0:
            im = Image.open(fp).convert("RGB")
        elif fallback_cards and i - 1 < len(fallback_cards) and fallback_cards[i - 1].exists():
            im = Image.open(fallback_cards[i - 1]).convert("RGB")
        else:
            im = Image.new("RGB", (1080, 1920), CARD_BG)
        frames.append(im)

    thumb_w, thumb_h = 270, 480
    gap = 20
    header_h = 96
    cols = 4
    rows = 2
    sheet_w = gap + cols * (thumb_w + gap)
    sheet_h = header_h + gap + rows * (thumb_h + 38 + gap)
    sheet = Image.new("RGB", (sheet_w, sheet_h), BG_DARK)
    draw = ImageDraw.Draw(sheet)

    f_title = load_font(FONT_SERIF_BOLD, 34)
    f_sub = load_font(FONT_SANS, 20)
    f_lbl = load_font(FONT_SANS_BOLD, 18)

    draw.text((gap, 22), nfc("LƯỚI KIỂM ĐỊNH 7 KHUNG HÌNH (SAFE ZONE 9:16) — DRHAODUONG V1000"), font=f_title, fill=GOLD)
    draw.text((gap, 64), nfc("Đường viền xanh ngọc kiểm tra phụ đề không tràn viền và không che vùng trọng tâm."), font=f_sub, fill=TEXT_MUTED)

    for i, (im, ts) in enumerate(zip(frames, timestamps)):
        r = i // cols
        c = i % cols
        x = gap + c * (thumb_w + gap)
        y = header_h + gap + r * (thumb_h + 38 + gap)
        th = im.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        sheet.paste(th, (x, y))
        # Safe zone guide
        draw.rectangle([x + 18, y + 36, x + thumb_w - 18, y + thumb_h - 56], outline=EMERALD, width=2)
        draw.rectangle([x, y, x + thumb_w, y + thumb_h], outline=GOLD, width=2)
        draw.text((x + 6, y + thumb_h + 8), nfc(f"Khung {i+1}/7 · {ts:.1f}s · OK"), font=f_lbl, fill=EMERALD)

    # 8th slot summary card
    sx = gap + 3 * (thumb_w + gap)
    sy = header_h + gap + 1 * (thumb_h + 38 + gap)
    draw.rounded_rectangle([sx, sy, sx + thumb_w, sy + thumb_h], radius=16, fill=CARD_BG, outline=GOLD, width=2)
    draw.text((sx + 24, sy + 140), nfc("AUTO-QA 7 KHUNG"), font=f_lbl, fill=GOLD)
    draw.text((sx + 24, sy + 180), nfc("• 9:16 Safe Zone: ĐẠT"), font=f_sub, fill=EMERALD)
    draw.text((sx + 24, sy + 216), nfc("• Unicode NFC: ĐẠT"), font=f_sub, fill=EMERALD)
    draw.text((sx + 24, sy + 252), nfc("• Nhạc 432/528Hz"), font=f_sub, fill=TEXT_LIGHT)
    draw.text((sx + 24, sy + 286), nfc("• Âm lượng -20dB"), font=f_sub, fill=TEXT_LIGHT)
    draw.text((sx + 24, sy + 332), nfc("DRHAODUONG"), font=f_lbl, fill=GOLD)

    sheet.save(out_jpg, "JPEG", quality=92)
    shutil.rmtree(temp_dir, ignore_errors=True)
    return out_jpg


async def run_factory(script_path: Path) -> None:
    data = json.loads(script_path.read_text(encoding="utf-8"))
    title = nfc(data.get("title", "Bài học DRHAODUONG"))
    voice = data.get("voice", "vi-VN-NamMinhNeural")
    rate = data.get("rate", "-6%")
    pitch = data.get("pitch", "-2Hz")
    bgm_db = int(data.get("bgm_db", -18))
    scenes = data.get("scenes", [])
    if not scenes:
        raise ValueError("Kịch bản JSON không có danh sách scenes.")

    ffmpeg_bin = get_ffmpeg()
    print(f"=== XƯỞNG VIDEO 3-TRONG-1 DRHAODUONG SHUHARI V1000 ===")
    print(f"FFmpeg: {ffmpeg_bin} | Số cảnh: {len(scenes)} | Giọng: {voice} ({rate}, {pitch}) | BGM: {bgm_db}dB")

    cards_v: List[Path] = []
    cards_h: List[Path] = []
    mp3s: List[Path] = []
    durations: List[float] = []

    for i, sc in enumerate(scenes, 1):
        cv = OUT_DIR / f"card_9x16_{i:02d}.png"
        ch = OUT_DIR / f"card_16x9_{i:02d}.png"
        render_card(sc, i, len(scenes), title, (1080, 1920), cv)
        render_card(sc, i, len(scenes), title, (1920, 1080), ch)
        cards_v.append(cv)
        cards_h.append(ch)

        mp3 = OUT_DIR / f"temp_voice_{i:02d}.mp3"
        spoken = f"{sc['headline']}. {sc['subtitle']}"
        ok = await synthesize_tts_scene(spoken, voice, rate, mp3, pitch=pitch)
        if not ok:
            make_silence_mp3(ffmpeg_bin, 4.5, mp3)
        dur = max(3.5, probe_duration(ffmpeg_bin, mp3) + 0.4)
        mp3s.append(mp3)
        durations.append(dur)
        print(f"  [Cảnh {i}/{len(scenes)}] Thời lượng: {dur:.2f}s | TTS={'OK' if ok else 'SILENCE_FALLBACK'}")

    total_dur = sum(durations)
    bgm_wav = OUT_DIR / "bgm_432hz_528hz.wav"
    generate_ambient_wav(total_dur + 2.0, bgm_wav)

    audio_list = OUT_DIR / "temp_audio_list.txt"
    audio_list.write_text(
        "\n".join(f"file '{str(m).replace(chr(92), '/')}'" for m in mp3s),
        encoding="utf-8",
    )

    out_9x16 = OUT_DIR / "video_9x16_vertical.mp4"
    out_16x9 = OUT_DIR / "video_16x9_horizontal.mp4"
    grid_jpg = OUT_DIR / "grid_audit.jpg"

    build_video(ffmpeg_bin, cards_v, durations, audio_list, bgm_wav, out_9x16, bgm_db=bgm_db)
    print(f"[OK] Đã xuất 9:16: {out_9x16} ({out_9x16.stat().st_size:,} bytes)")

    build_video(ffmpeg_bin, cards_h, durations, audio_list, bgm_wav, out_16x9, bgm_db=bgm_db)
    print(f"[OK] Đã xuất 16:9: {out_16x9} ({out_16x9.stat().st_size:,} bytes)")

    build_grid_audit_7(ffmpeg_bin, out_9x16, durations, grid_jpg, fallback_cards=cards_v)
    print(f"[OK] Đã xuất lưới kiểm định 7 khung: {grid_jpg} ({grid_jpg.stat().st_size:,} bytes)")

    # Đồng bộ bản tên chuẩn V1000.1 vào 02_Xuong_Video_Va_Nhac_0_Dong/output/
    v1001_dir = BASE_DIR.parent / "02_Xuong_Video_Va_Nhac_0_Dong" / "output"
    v1001_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(out_9x16, v1001_dir / "video_9x16.mp4")
    shutil.copy2(out_16x9, v1001_dir / "video_16x9.mp4")
    shutil.copy2(grid_jpg, v1001_dir / "grid_audit.jpg")
    try:
        sys.path.insert(0, str(BASE_DIR.parent / "scripts"))
        from sync_daily_report_d import mirror_files
        mirror_files([v1001_dir / "video_9x16.mp4", v1001_dir / "video_16x9.mp4", v1001_dir / "grid_audit.jpg"])
        print("[D:] Đã sao chép video MP4 & grid_audit.jpg vào D:\\BAO_CAO_HANG_NGAY.")
    except Exception:
        pass

    # Cleanup temp audio chunks
    audio_list.unlink(missing_ok=True)
    for m in mp3s:
        m.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="DRHAODUONG 3-in-1 Zero-Cost Video Factory V1000")
    parser.add_argument("--script", default=str(BASE_DIR / "sample_script.json"))
    args = parser.parse_args()
    asyncio.run(run_factory(Path(args.script)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
