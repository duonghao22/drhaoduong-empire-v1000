# -*- coding: utf-8 -*-
"""
DRHAODUONG Empire V1000 — Bộ Xuất Bản Học Liệu HTML 4D Không Ghi Đè (publish_4d_post.py)
- Chuẩn hóa toàn bộ văn bản về Unicode NFC (UTF-8 dựng sẵn) chống lệch/tách dấu tiếng Việt.
- Nhúng Google Fonts hỗ trợ đầy đủ tiếng Việt: Be Vietnam Pro, Lora, Inter, Patrick Hand.
- 5 chế độ hiển thị THỰC THỤ (mỗi nút đổi hẳn bố cục, nội dung và hình ảnh/sơ đồ SVG):
  1. Điện Ảnh 4D (Nền xanh đen hoàng gia + 3 thẻ lật 3D Đỏ trầm -> Xanh ngọc)
  2. Chân Thực (Bố cục đời thường sáng tương phản cao + SVG nhịp sinh học 24 giờ)
  3. Infographic (Sơ đồ 3 trụ cột Thân – Tâm – Trí + quy trình Bản chất -> Ví dụ -> Ứng dụng)
  4. Bức Vẽ (Tranh minh họa SVG nghệ thuật "Cỗ xe đời người & Gốc bonsai dưới nắng bình minh")
  5. Sketchnote (Trang sổ tay giấy kem chấm bi, chữ viết tay Patrick Hand, mũi tên dẫn hướng)
- Gộp gọn thanh phụ đề trực tiếp + thanh công cụ vào 1 dock đáy duy nhất, thêm padding-bottom: 190px.
- Hỗ trợ --overwrite-slug để nâng cấp tại chỗ một bài đã tồn tại khi cần bảo trì.
"""
import argparse
import datetime as dt
import html
import json
import sys
import unicodedata
from pathlib import Path
from typing import Dict, List, Optional

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ROOT_DIR = Path(__file__).resolve().parent.parent
POSTS_DIR = ROOT_DIR / "posts"
DATA_DIR = ROOT_DIR / "data"
POSTS_JSON = DATA_DIR / "posts.json"


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", str(s or ""))


def build_4d_html(
    title: str,
    group: str,
    summary: str,
    cards: List[Dict],
    essence: str,
    example: str,
    application: str,
    date_str: str,
    hero_image_src: str = "",
) -> str:
    cards_html = []
    for i, c in enumerate(cards, 1):
        cards_html.append(f"""
        <div class="flip-card" onclick="this.classList.toggle('flipped')" onkeydown="if(event.key==='Enter'||event.key===' ')this.classList.toggle('flipped')" role="button" tabindex="0" aria-label="Lật thẻ {i}">
          <div class="flip-inner">
            <div class="flip-front">
              <span class="pill-front">Lầm tưởng #{i}</span>
              <h3>{html.escape(nfc(c['front_title']))}</h3>
              <p>{html.escape(nfc(c['front_body']))}</p>
              <span class="tap-hint">Chạm để lật sang bản chất →</span>
            </div>
            <div class="flip-back">
              <span class="pill-back">Bản chất &amp; Ứng dụng #{i}</span>
              <h3>{html.escape(nfc(c['back_title']))}</h3>
              <p>{html.escape(nfc(c['back_body']))}</p>
              <span class="tap-hint">← Chạm để lật lại</span>
            </div>
          </div>
        </div>""")

    narr_script = nfc(
        f"{title.strip().rstrip('.')}. "
        f"Bản chất: {essence.strip().rstrip('.')}. "
        f"Ví dụ: {example.strip().rstrip('.')}. "
        f"Ứng dụng: {application.strip().rstrip('.')}. "
        + " ".join(
            f"{c['back_title'].strip().rstrip('.')}: {c['back_body'].strip().rstrip('.')}."
            for c in cards
        )
    )

    doc = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(nfc(title))} — Học Liệu 4D DRHAODUONG</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&family=Inter:wght@400;500;600;700&family=Lora:ital,wght@0,600;0,700;1,500&family=Patrick+Hand&display=swap" rel="stylesheet">
<style>
  :root {{
    --bg: #0B1120;
    --surface: #151C2C;
    --surface-soft: #1B253A;
    --border: #2A3752;
    --gold: #D4AF37;
    --emerald: #10B981;
    --sky: #38BDF8;
    --text: #F1F5F9;
    --muted: #94A3B8;
    --font-head: 'Lora', 'Be Vietnam Pro', serif;
    --font-body: 'Be Vietnam Pro', 'Inter', 'Segoe UI', Arial, sans-serif;
    --font-sketch: 'Patrick Hand', 'Be Vietnam Pro', cursive;
    --fs: 16px;
  }}
  * {{ box-sizing: border-box; }}
  img, svg {{ max-width: 100%; height: auto; }}
  img {{ object-fit: contain; }}
  html {{ scroll-behavior: smooth; font-size: var(--fs); }}
  body {{
    margin: 0;
    font-family: var(--font-body);
    background: var(--bg);
    color: var(--text);
    line-height: 1.65;
    padding-bottom: 190px;
    min-height: 100vh;
    transition: background .35s ease, color .35s ease;
    -webkit-font-smoothing: antialiased;
    text-rendering: optimizeLegibility;
  }}

  /* Theme theo 5 chế độ */
  body.mode-cinema {{
    background: radial-gradient(circle at 20% 0%, #1B2848 0%, #0B1120 62%), #0B1120;
    color: #F1F5F9;
  }}
  body.mode-real {{
    background: #F4F6FA;
    color: #0F172A;
    --surface: #FFFFFF;
    --surface-soft: #EFF4FB;
    --border: #CBD5E1;
    --text: #0F172A;
    --muted: #475569;
  }}
  body.mode-info {{
    background: linear-gradient(160deg, #091326 0%, #0E1D34 55%, #07101F 100%);
    color: #F1F5F9;
    --surface: #11223B;
    --surface-soft: #172E4E;
    --border: #28466E;
  }}
  body.mode-art {{
    background: radial-gradient(circle at 50% 10%, #2B2133 0%, #12111D 58%, #090B14 100%);
    color: #F8F4EC;
    --surface: #1C1A29;
    --surface-soft: #252236;
    --border: #3D3554;
  }}
  body.mode-sketch {{
    background-color: #FAF5E8;
    background-image: radial-gradient(#C8BFA8 1px, transparent 1px);
    background-size: 22px 22px;
    color: #1F2937;
    --surface: #FFFDF7;
    --surface-soft: #FEF3C7;
    --border: #A39274;
    --text: #1F2937;
    --muted: #4B5563;
  }}

  /* Thanh điều hướng trên */
  header {{
    position: sticky; top: 0; z-index: 30;
    background: rgba(11, 17, 32, 0.94);
    backdrop-filter: blur(12px);
    border-bottom: 1px solid var(--border);
    padding: 12px 18px;
  }}
  body.mode-real header {{ background: rgba(255, 255, 255, 0.95); }}
  body.mode-sketch header {{ background: rgba(250, 245, 232, 0.96); }}

  .top-row {{
    max-width: 1140px; margin: 0 auto;
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
  }}
  .brand {{
    color: var(--gold); font-weight: 800; font-size: 14px; letter-spacing: .4px;
    text-decoration: none; white-space: nowrap;
  }}
  body.mode-real .brand {{ color: #9A7209; }}
  body.mode-sketch .brand {{ color: #7C2D12; font-family: var(--font-sketch); font-size: 18px; }}

  .mode-bar {{ display: flex; flex-wrap: wrap; gap: 6px; }}
  .mode-btn, .dock-btn {{
    cursor: pointer;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text);
    padding: 7px 14px;
    border-radius: 999px;
    font-family: var(--font-body);
    font-size: 13px;
    font-weight: 600;
    transition: transform .15s, border-color .2s, background .2s, color .2s;
  }}
  .mode-btn:hover, .dock-btn:hover {{ border-color: var(--gold); transform: translateY(-1px); }}
  .mode-btn.active {{
    background: linear-gradient(135deg, #D4AF37, #B89124);
    color: #0B1120;
    border-color: #D4AF37;
    font-weight: 700;
  }}
  body.mode-sketch .mode-btn.active {{
    background: #92400E; color: #FFFDF7; border-color: #78350F;
  }}

  main {{ max-width: 1140px; margin: 26px auto 0; padding: 0 20px; }}
  .hidden {{ display: none !important; }}

  .mode-view {{ animation: fadeIn .3s ease; }}
  @keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: translateY(0); }} }}

  /* Hero chung */
  .hero {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 22px;
    padding: 28px;
    box-shadow: 0 20px 44px rgba(0, 0, 0, 0.24);
    margin-bottom: 22px;
  }}
  body.mode-real .hero {{ box-shadow: 0 10px 28px rgba(15, 23, 42, 0.08); }}
  .tag {{
    display: inline-block; padding: 5px 13px; border-radius: 999px;
    background: rgba(16, 185, 129, 0.16); color: #10B981;
    border: 1px solid rgba(16, 185, 129, 0.45);
    font-size: 12px; font-weight: 700;
  }}
  body.mode-real .tag {{ color: #047857; background: #D1FAE5; border-color: #34D399; }}
  h1 {{
    font-family: var(--font-head);
    color: var(--gold);
    font-size: clamp(25px, 3.6vw, 40px);
    margin: 12px 0 10px;
    line-height: 1.3;
    font-weight: 700;
  }}
  body.mode-real h1 {{ color: #0F172A; }}
  body.mode-info h1 {{ color: #38BDF8; }}
  body.mode-sketch h1 {{ font-family: var(--font-sketch); color: #7C2D12; font-size: clamp(30px, 4.2vw, 46px); }}
  .lead {{ color: var(--muted); font-size: 1rem; margin: 0; max-width: 780px; }}

  /* Grid 3 cột */
  .grid-3 {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
    gap: 16px; margin-bottom: 24px;
  }}
  .info-card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 20px;
  }}
  .info-card h2 {{
    font-family: var(--font-head); font-size: 1.125rem; color: var(--emerald); margin: 0 0 8px;
  }}
  body.mode-real .info-card h2 {{ color: #047857; }}
  .info-card p {{ margin: 0; font-size: 0.94rem; }}

  .section-title {{
    font-family: var(--font-head); color: var(--gold); font-size: 22px; margin: 22px 0 14px;
  }}
  body.mode-real .section-title {{ color: #0F172A; }}
  body.mode-info .section-title {{ color: #38BDF8; }}
  body.mode-sketch .section-title {{ font-family: var(--font-sketch); color: #7C2D12; font-size: 28px; }}

  /* Thẻ lật 3D Đỏ trầm -> Xanh ngọc */
  .flip-grid {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr));
    gap: 18px; margin-bottom: 16px;
  }}
  .flip-card {{ perspective: 1200px; height: 268px; cursor: pointer; outline: none; }}
  .flip-inner {{
    position: relative; width: 100%; height: 100%;
    transform-style: preserve-3d;
    transition: transform .65s cubic-bezier(.22, .8, .26, 1);
  }}
  .flip-card.flipped .flip-inner {{ transform: rotateY(180deg); }}
  .flip-front, .flip-back {{
    position: absolute; inset: 0; backface-visibility: hidden; -webkit-backface-visibility: hidden;
    border-radius: 18px; padding: 22px;
    display: flex; flex-direction: column; justify-content: space-between;
    box-shadow: 0 14px 30px rgba(0, 0, 0, 0.28);
  }}
  .flip-front {{
    background: linear-gradient(145deg, #7F1D1D, #450A0A);
    border: 1.5px solid #DC2626; color: #FEE2E2;
  }}
  .flip-back {{
    background: linear-gradient(145deg, #065F46, #022C22);
    border: 1.5px solid #10B981; color: #ECFDF5;
    transform: rotateY(180deg);
  }}
  .pill-front, .pill-back {{
    font-size: 11px; font-weight: 800; letter-spacing: .5px; text-transform: uppercase; opacity: .92;
  }}
  .flip-front h3, .flip-back h3 {{
    margin: 6px 0; font-size: 1.18rem; font-family: var(--font-head); line-height: 1.35;
  }}
  .flip-front p, .flip-back p {{ margin: 0; font-size: 0.92rem; line-height: 1.55; opacity: .96; }}
  .tap-hint {{ font-size: 12px; opacity: .88; text-align: right; font-weight: 600; }}

  /* Khung SVG trực quan */
  .visual-panel {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 22px;
    margin-bottom: 20px;
    box-shadow: 0 14px 32px rgba(0, 0, 0, 0.16);
  }}
  .visual-panel svg {{ width: 100%; height: auto; display: block; }}

  /* Mode Chân Thực — Routine cards */
  .real-layout {{ display: grid; grid-template-columns: 1.05fr 1fr; gap: 20px; align-items: stretch; }}
  .routine-list {{ display: flex; flex-direction: column; gap: 12px; }}
  .routine-item {{
    display: flex; gap: 14px; align-items: flex-start;
    background: var(--surface); border: 1px solid var(--border);
    border-left: 5px solid #059669; border-radius: 14px; padding: 14px 16px;
    box-shadow: 0 6px 16px rgba(15, 23, 42, 0.05);
  }}
  .routine-time {{
    min-width: 72px; font-weight: 800; font-size: 14px;
    color: #047857; background: #D1FAE5; padding: 5px 8px;
    border-radius: 8px; text-align: center;
  }}
  .routine-item h3 {{ margin: 0 0 3px; font-size: 1rem; color: #0F172A; font-family: var(--font-body); }}
  .routine-item p {{ margin: 0; font-size: 0.88rem; color: #334155; }}
  .fs-group {{ display: inline-flex; align-items: center; gap: 4px; }}
  .fs-btn {{
    cursor: pointer; border: 1px solid var(--border); background: var(--surface); color: var(--text);
    padding: 5px 10px; border-radius: 999px; font-size: 12px; font-weight: 700; font-family: var(--font-body);
  }}
  .fs-btn.active {{ border-color: var(--gold); color: #0B1120; background: var(--gold); }}

  /* Mode Infographic — Metric cards */
  .kpi-row {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 14px; margin-bottom: 18px; }}
  .kpi-card {{
    background: linear-gradient(145deg, #132948, #0D1C33);
    border: 1px solid #2A4D7B; border-radius: 16px; padding: 18px; text-align: center;
  }}
  .kpi-num {{ font-size: 32px; font-weight: 800; color: #38BDF8; font-family: var(--font-head); }}
  .kpi-label {{ font-size: 13px; color: #CBD5E1; margin-top: 4px; }}

  /* Mode Bức Vẽ — Art Frame */
  .art-frame {{
    background: linear-gradient(145deg, #271E17, #17141C);
    border: 6px solid #B89124;
    border-radius: 20px;
    padding: 14px;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.55);
    margin-bottom: 20px;
  }}
  .art-frame svg {{ border-radius: 12px; width: 100%; height: auto; display: block; }}
  .art-caption {{
    text-align: center; font-family: var(--font-head); font-style: italic;
    color: #FDE68A; font-size: 16px; margin-top: 12px;
  }}

  /* Mode Sketchnote */
  .sketch-board {{
    font-family: var(--font-sketch);
    background: #FFFDF7;
    border: 2.5px dashed #78350F;
    border-radius: 22px;
    padding: 26px;
    box-shadow: 6px 6px 0 rgba(120, 53, 15, 0.14);
    margin-bottom: 22px;
  }}
  .sketch-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 18px; margin-top: 16px; }}
  .sticky {{
    border-radius: 14px; padding: 18px; font-size: 19px; line-height: 1.45;
    border: 2px solid #78350F; color: #1F2937;
    box-shadow: 4px 4px 0 rgba(31, 41, 55, 0.12);
  }}
  .sticky-yellow {{ background: #FEF3C7; transform: rotate(-1deg); }}
  .sticky-green {{ background: #DCFCE7; transform: rotate(1deg); }}
  .sticky-blue {{ background: #E0F2FE; transform: rotate(-0.8deg); }}
  .sticky h3 {{ margin: 0 0 8px; font-size: 23px; color: #7C2D12; }}
  .sketch-check {{ list-style: none; padding: 0; margin: 14px 0 0; font-size: 20px; }}
  .sketch-check li {{ margin-bottom: 8px; }}

  /* Bút vẽ màn hình */
  #drawCanvas {{ position: fixed; inset: 0; z-index: 45; pointer-events: none; }}
  #drawCanvas.drawing {{ pointer-events: auto; cursor: crosshair; }}

  /* Thanh đáy HỢP NHẤT (phụ đề + nút điều khiển gọn gàng, không chồng chéo) */
  .bottom-dock {{
    position: fixed; left: 50%; transform: translateX(-50%); bottom: 10px; z-index: 60;
    width: min(96vw, 1080px);
    background: rgba(11, 17, 32, 0.96);
    border: 1.5px solid rgba(212, 175, 55, 0.65);
    border-radius: 18px;
    padding: 10px 14px;
    box-shadow: 0 14px 36px rgba(0, 0, 0, 0.5);
    backdrop-filter: blur(12px);
  }}
  .dock-subtitle {{
    color: #F8FAFC; font-size: 13.5px; line-height: 1.45;
    text-align: center; padding: 0 8px 8px;
    border-bottom: 1px solid rgba(148, 163, 184, 0.22);
    margin-bottom: 8px;
    max-height: 76px; overflow-y: auto;
  }}
  .dock-controls {{
    display: flex; flex-wrap: wrap; justify-content: center; align-items: center; gap: 7px;
  }}
  .dock-controls .dock-btn {{
    background: #151C2C; color: #F1F5F9; border-color: #334155; padding: 6px 12px; font-size: 12.5px;
  }}
  .dock-controls .dock-btn:hover, .dock-controls .dock-btn.active {{
    border-color: #D4AF37; color: #D4AF37; background: rgba(212, 175, 55, 0.14);
  }}
  .ink-dot {{ width: 22px; height: 22px; border-radius: 50%; padding: 0; border: 2px solid #FFFFFF; cursor: pointer; }}

  @media (max-width: 820px) {{
    .real-layout {{ grid-template-columns: 1fr; }}
  }}
  @media (max-width: 640px) {{
    body {{ padding-bottom: 230px; }}
    .bottom-dock {{ bottom: 6px; padding: 8px 10px; }}
    .dock-subtitle {{ font-size: 12.5px; }}
    .flip-card {{ height: 290px; }}
  }}
</style>
</head>
<body class="mode-cinema">
<canvas id="drawCanvas"></canvas>

<header>
  <div class="top-row">
    <a class="brand" href="../../index.html">← TRANG CHỦ DRHAODUONG V1000</a>
    <div class="mode-bar" role="group" aria-label="5 chế độ hiển thị tương tác">
      <button class="mode-btn active" data-mode="cinema" onclick="setMode('cinema', this)">Điện Ảnh 4D</button>
      <button class="mode-btn" data-mode="real" onclick="setMode('real', this)">Chân Thực</button>
      <button class="mode-btn" data-mode="info" onclick="setMode('info', this)">Infographic</button>
      <button class="mode-btn" data-mode="art" onclick="setMode('art', this)">Bức Vẽ</button>
      <button class="mode-btn" data-mode="sketch" onclick="setMode('sketch', this)">Sketchnote</button>
    </div>
    <div class="fs-group" role="group" aria-label="Điều chỉnh cỡ chữ cho người 40 đến 65 tuổi">
      <button class="fs-btn" data-fs="14" onclick="setFontSize(14)">A-</button>
      <button class="fs-btn active" data-fs="16" onclick="setFontSize(16)">Chuẩn</button>
      <button class="fs-btn" data-fs="19" onclick="setFontSize(19)">A+</button>
    </div>
  </div>
</header>

<main id="modeStage">
  <!-- CHẾ ĐỘ 1: ĐIỆN ẢNH 4D -->
  <section id="view-cinema" class="mode-view">
    <div class="hero">
      <span class="tag">Chế độ Điện Ảnh 4D · {html.escape(nfc(group))} · {html.escape(date_str)} · DRHAODUONG</span>
      <h1>{html.escape(nfc(title))}</h1>
      <p class="lead">{html.escape(nfc(summary))}</p>
      {f'<div style="margin-top:16px;text-align:center;"><img src="{html.escape(hero_image_src)}" alt="{html.escape(nfc(title))}" style="max-height:420px;border-radius:14px;border:1px solid var(--border);object-fit:contain;"></div>' if hero_image_src else ''}
    </div>

    <div class="grid-3">
      <article class="info-card">
        <h2>1. Bản chất</h2>
        <p>{html.escape(nfc(essence))}</p>
      </article>
      <article class="info-card">
        <h2>2. Ví dụ</h2>
        <p>{html.escape(nfc(example))}</p>
      </article>
      <article class="info-card">
        <h2>3. Ứng dụng</h2>
        <p>{html.escape(nfc(application))}</p>
      </article>
    </div>

    <h2 class="section-title">Thẻ lật 3D: Đỏ trầm (Lầm tưởng) → Xanh ngọc (Bản chất)</h2>
    <div class="flip-grid" id="cinemaFlipGrid">
      {''.join(cards_html)}
    </div>
  </section>

  <!-- CHẾ ĐỘ 2: CHÂN THỰC (Bố cục đời thường + SVG Nhịp sinh học 24h) -->
  <section id="view-real" class="mode-view hidden">
    <div class="hero">
      <span class="tag">Chế độ Chân Thực · Thực hành đời thường rõ nét</span>
      <h1>Nhịp Sống 24 Giờ Cho Cỗ Xe Đời Người</h1>
      <p class="lead">Tối giản, sáng rõ và dễ làm ngay tại nhà: chỉ cần giữ đúng 4 khung giờ cốt lõi mỗi ngày để năng lượng bền bỉ mà không cần gồng ép.</p>
    </div>

    <div class="real-layout">
      <div class="visual-panel" style="display:flex;flex-direction:column;justify-content:center;">
        <h2 style="font-family:var(--font-head);margin:0 0 12px;color:#0F172A;font-size:20px;text-align:center;">Sơ Đồ Nhịp Sinh Học 24 Giờ</h2>
        <svg viewBox="0 0 420 420" role="img" aria-label="Sơ đồ nhịp sinh học 24 giờ">
          <defs>
            <linearGradient id="ringGrad" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stop-color="#10B981"/>
              <stop offset="50%" stop-color="#D4AF37"/>
              <stop offset="100%" stop-color="#1E3A8A"/>
            </linearGradient>
          </defs>
          <circle cx="210" cy="210" r="158" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="2"/>
          <circle cx="210" cy="210" r="134" fill="none" stroke="url(#ringGrad)" stroke-width="22" stroke-dasharray="780 62" stroke-linecap="round"/>
          <!-- Các cung thời gian -->
          <path d="M210,76 A134,134 0 0,1 344,210" fill="none" stroke="#F59E0B" stroke-width="10" stroke-linecap="round"/>
          <path d="M344,210 A134,134 0 0,1 210,344" fill="none" stroke="#10B981" stroke-width="10" stroke-linecap="round"/>
          <path d="M210,344 A134,134 0 0,1 76,210" fill="none" stroke="#3B82F6" stroke-width="10" stroke-linecap="round"/>
          <path d="M76,210 A134,134 0 0,1 210,76" fill="none" stroke="#1E293B" stroke-width="10" stroke-linecap="round"/>
          <!-- Vòng giữa -->
          <circle cx="210" cy="210" r="82" fill="#0F172A"/>
          <text x="210" y="198" text-anchor="middle" fill="#D4AF37" font-family="Be Vietnam Pro, sans-serif" font-size="14" font-weight="700">NHỊP 24 GIỜ</text>
          <text x="210" y="220" text-anchor="middle" fill="#FFFFFF" font-family="Be Vietnam Pro, sans-serif" font-size="17" font-weight="800">Thân · Tâm · Trí</text>
          <text x="210" y="242" text-anchor="middle" fill="#94A3B8" font-family="Be Vietnam Pro, sans-serif" font-size="11">DRHAODUONG</text>
          <!-- Mốc 4 hướng -->
          <circle cx="210" cy="52" r="22" fill="#FEF3C7" stroke="#D97706" stroke-width="2.5"/>
          <text x="210" y="57" text-anchor="middle" fill="#92400E" font-family="Be Vietnam Pro, sans-serif" font-size="11" font-weight="800">05:30</text>
          <text x="210" y="22" text-anchor="middle" fill="#0F172A" font-family="Be Vietnam Pro, sans-serif" font-size="13" font-weight="700">Nước ấm &amp; thở chậm</text>

          <circle cx="368" cy="210" r="22" fill="#D1FAE5" stroke="#059669" stroke-width="2.5"/>
          <text x="368" y="215" text-anchor="middle" fill="#065F46" font-family="Be Vietnam Pro, sans-serif" font-size="11" font-weight="800">08:30</text>
          <text x="368" y="248" text-anchor="middle" fill="#0F172A" font-family="Be Vietnam Pro, sans-serif" font-size="12" font-weight="700">Ô 2 Kim Cương</text>

          <circle cx="210" cy="368" r="22" fill="#DBEAFE" stroke="#2563EB" stroke-width="2.5"/>
          <text x="210" y="373" text-anchor="middle" fill="#1E40AF" font-family="Be Vietnam Pro, sans-serif" font-size="11" font-weight="800">17:30</text>
          <text x="210" y="406" text-anchor="middle" fill="#0F172A" font-family="Be Vietnam Pro, sans-serif" font-size="13" font-weight="700">Đi bộ nhẹ thả lỏng</text>

          <circle cx="52" cy="210" r="22" fill="#E2E8F0" stroke="#1E293B" stroke-width="2.5"/>
          <text x="52" y="215" text-anchor="middle" fill="#0F172A" font-family="Be Vietnam Pro, sans-serif" font-size="11" font-weight="800">22:30</text>
          <text x="52" y="248" text-anchor="middle" fill="#0F172A" font-family="Be Vietnam Pro, sans-serif" font-size="12" font-weight="700">Ngủ sâu nạp lại</text>
        </svg>
      </div>

      <div class="routine-list">
        <div class="routine-item">
          <div class="routine-time">05:30</div>
          <div>
            <h3>Uống nước ấm &amp; 10 nhịp thở sâu</h3>
            <p>Trước khi mở điện thoại, đánh thức hệ tiêu hóa và đầu óc nhẹ nhàng bằng một ly nước ấm vừa tay.</p>
          </div>
        </div>
        <div class="routine-item">
          <div class="routine-time">06:00</div>
          <div>
            <h3>Đi bộ nhẹ 20–30 phút đón nắng sớm</h3>
            <p>Không cần chạy gắng sức. Nhịp bước đều giúp cỗ xe đời người nóng máy êm và tinh thần sáng rõ.</p>
          </div>
        </div>
        <div class="routine-item">
          <div class="routine-time">08:30</div>
          <div>
            <h3>Chạm Ô 2 Kim Cương đầu ngày</h3>
            <p>Giải quyết một việc quan trọng dài hạn (sức bền, gia đình, tri thức) trước khi bị cuốn vào tin nhắn gấp.</p>
          </div>
        </div>
        <div class="routine-item">
          <div class="routine-time">22:30</div>
          <div>
            <h3>Hạ màn hình, khép lại trong an tĩnh</h3>
            <p>Để điện thoại xa giường ngủ, ghi lại một điều biết ơn trong ngày để giấc ngủ sâu như thay dầu cho động cơ.</p>
          </div>
        </div>
      </div>
    </div>
  </section>

  <!-- CHẾ ĐỘ 3: INFOGRAPHIC (Sơ đồ 3 trụ cột + Quy trình Bản chất -> Ví dụ -> Ứng dụng) -->
  <section id="view-info" class="mode-view hidden">
    <div class="hero">
      <span class="tag">Chế độ Infographic · Trực quan hóa dữ liệu &amp; Quy trình</span>
      <h1>Bản Đồ 3 Trụ Cột Thân – Tâm – Trí</h1>
      <p class="lead">Tóm tắt toàn bộ bài học thành các con số neo trí nhớ và sơ đồ dòng chảy rõ ràng, chỉ cần lướt một lượt là nắm trọn cốt lõi.</p>
    </div>

    <div class="kpi-row">
      <div class="kpi-card">
        <div class="kpi-num">60 giây</div>
        <div class="kpi-label">Tự soi 3 trục mỗi sáng</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-num">30 phút</div>
        <div class="kpi-label">Dành riêng Ô 2 Kim Cương</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-num">22h30</div>
        <div class="kpi-label">Mốc giờ nạp năng lượng đêm</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-num">80–10–10</div>
        <div class="kpi-label">Phân bổ ý định · hệ thống · duyệt cuối</div>
      </div>
    </div>

    <div class="visual-panel">
      <h2 style="font-family:var(--font-head);margin:0 0 14px;color:#38BDF8;font-size:21px;">Sơ Đồ 3 Trụ Cột Cân Bằng</h2>
      <svg viewBox="0 0 920 300" role="img" aria-label="Sơ đồ Infographic 3 trụ cột Thân Tâm Trí">
        <!-- Trụ 1: Thân -->
        <rect x="20" y="20" width="270" height="250" rx="18" fill="#0B2239" stroke="#10B981" stroke-width="2.5"/>
        <circle cx="155" cy="70" r="28" fill="#065F46"/>
        <text x="155" y="76" text-anchor="middle" fill="#ECFDF5" font-family="Be Vietnam Pro, sans-serif" font-size="14" font-weight="800">THÂN</text>
        <text x="155" y="122" text-anchor="middle" fill="#FFFFFF" font-family="Lora, Be Vietnam Pro, serif" font-size="19" font-weight="700">Nền tảng thể lực</text>
        <text x="155" y="152" text-anchor="middle" fill="#CBD5E1" font-family="Be Vietnam Pro, sans-serif" font-size="13">Giấc ngủ sâu · Nước ấm</text>
        <text x="155" y="174" text-anchor="middle" fill="#CBD5E1" font-family="Be Vietnam Pro, sans-serif" font-size="13">Đi bộ nhẹ · Hơi thở chậm</text>
        <rect x="52" y="208" width="206" height="14" rx="7" fill="#1E293B"/>
        <rect x="52" y="208" width="174" height="14" rx="7" fill="#10B981"/>
        <text x="155" y="246" text-anchor="middle" fill="#10B981" font-family="Be Vietnam Pro, sans-serif" font-size="12" font-weight="700">Nhịp bảo dưỡng hằng ngày</text>

        <!-- Trụ 2: Tâm -->
        <rect x="325" y="20" width="270" height="250" rx="18" fill="#0B2239" stroke="#D4AF37" stroke-width="2.5"/>
        <circle cx="460" cy="70" r="28" fill="#78350F"/>
        <text x="460" y="76" text-anchor="middle" fill="#FEF3C7" font-family="Be Vietnam Pro, sans-serif" font-size="14" font-weight="800">TÂM</text>
        <text x="460" y="122" text-anchor="middle" fill="#FFFFFF" font-family="Lora, Be Vietnam Pro, serif" font-size="19" font-weight="700">Gốc rễ an tĩnh</text>
        <text x="460" y="152" text-anchor="middle" fill="#CBD5E1" font-family="Be Vietnam Pro, sans-serif" font-size="13">Nhìn chậm · Bớt phản ứng vội</text>
        <text x="460" y="174" text-anchor="middle" fill="#CBD5E1" font-family="Be Vietnam Pro, sans-serif" font-size="13">Viết 3 dòng biết ơn mỗi tối</text>
        <rect x="357" y="208" width="206" height="14" rx="7" fill="#1E293B"/>
        <rect x="357" y="208" width="160" height="14" rx="7" fill="#D4AF37"/>
        <text x="460" y="246" text-anchor="middle" fill="#D4AF37" font-family="Be Vietnam Pro, sans-serif" font-size="12" font-weight="700">Gốc bonsai qua giông bão</text>

        <!-- Trụ 3: Trí -->
        <rect x="630" y="20" width="270" height="250" rx="18" fill="#0B2239" stroke="#38BDF8" stroke-width="2.5"/>
        <circle cx="765" cy="70" r="28" fill="#075985"/>
        <text x="765" y="76" text-anchor="middle" fill="#E0F2FE" font-family="Be Vietnam Pro, sans-serif" font-size="14" font-weight="800">TRÍ</text>
        <text x="765" y="122" text-anchor="middle" fill="#FFFFFF" font-family="Lora, Be Vietnam Pro, serif" font-size="19" font-weight="700">Tư duy hệ thống</text>
        <text x="765" y="152" text-anchor="middle" fill="#CBD5E1" font-family="Be Vietnam Pro, sans-serif" font-size="13">Ưu tiên đúng · Không ôm đồm</text>
        <text x="765" y="174" text-anchor="middle" fill="#CBD5E1" font-family="Be Vietnam Pro, sans-serif" font-size="13">Quy tắc 80–10–10 rõ ràng</text>
        <rect x="662" y="208" width="206" height="14" rx="7" fill="#1E293B"/>
        <rect x="662" y="208" width="184" height="14" rx="7" fill="#38BDF8"/>
        <text x="765" y="246" text-anchor="middle" fill="#38BDF8" font-family="Be Vietnam Pro, sans-serif" font-size="12" font-weight="700">Sáng suốt chọn việc trọng tâm</text>
      </svg>
    </div>

    <div class="visual-panel">
      <h2 style="font-family:var(--font-head);margin:0 0 14px;color:#D4AF37;font-size:21px;">Quy Trình 3 Bước: Bản Chất → Ví Dụ → Ứng Dụng</h2>
      <svg viewBox="0 0 920 150" role="img" aria-label="Quy trình Bản chất Ví dụ Ứng dụng">
        <rect x="18" y="20" width="260" height="110" rx="16" fill="#172E4E" stroke="#38BDF8" stroke-width="2"/>
        <text x="148" y="54" text-anchor="middle" fill="#38BDF8" font-family="Be Vietnam Pro, sans-serif" font-size="13" font-weight="800">BƯỚC 1 · BẢN CHẤT</text>
        <text x="148" y="84" text-anchor="middle" fill="#F8FAFC" font-family="Be Vietnam Pro, sans-serif" font-size="14">Soi ba đồng hồ Thân – Tâm – Trí</text>
        <text x="148" y="106" text-anchor="middle" fill="#94A3B8" font-family="Be Vietnam Pro, sans-serif" font-size="12">Hiểu đúng gốc rễ trước khi làm</text>

        <polygon points="326,75 310,65 310,85" fill="#D4AF37"/>
        <line x1="286" y1="75" x2="318" y2="75" stroke="#D4AF37" stroke-width="4" stroke-linecap="round"/>

        <rect x="330" y="20" width="260" height="110" rx="16" fill="#172E4E" stroke="#D4AF37" stroke-width="2"/>
        <text x="460" y="54" text-anchor="middle" fill="#D4AF37" font-family="Be Vietnam Pro, sans-serif" font-size="13" font-weight="800">BƯỚC 2 · VÍ DỤ</text>
        <text x="460" y="84" text-anchor="middle" fill="#F8FAFC" font-family="Be Vietnam Pro, sans-serif" font-size="14">Ly nước ấm &amp; 10 phút yên tĩnh</text>
        <text x="460" y="106" text-anchor="middle" fill="#94A3B8" font-family="Be Vietnam Pro, sans-serif" font-size="12">Liên hệ ngay vào đời sống thật</text>

        <polygon points="638,75 622,65 622,85" fill="#10B981"/>
        <line x1="598" y1="75" x2="630" y2="75" stroke="#10B981" stroke-width="4" stroke-linecap="round"/>

        <rect x="642" y="20" width="260" height="110" rx="16" fill="#064E3B" stroke="#10B981" stroke-width="2"/>
        <text x="772" y="54" text-anchor="middle" fill="#6EE7B7" font-family="Be Vietnam Pro, sans-serif" font-size="13" font-weight="800">BƯỚC 3 · ỨNG DỤNG</text>
        <text x="772" y="84" text-anchor="middle" fill="#FFFFFF" font-family="Be Vietnam Pro, sans-serif" font-size="14">Giữ 30 phút Ô 2 Kim Cương</text>
        <text x="772" y="106" text-anchor="middle" fill="#D1FAE5" font-family="Be Vietnam Pro, sans-serif" font-size="12">Làm đều đặn nhẹ nhàng mỗi ngày</text>
      </svg>
    </div>
  </section>

  <!-- CHẾ ĐỘ 4: BỨC VẼ (Tranh minh họa SVG nghệ thuật Cỗ xe đời người & Gốc bonsai) -->
  <section id="view-art" class="mode-view hidden">
    <div class="hero">
      <span class="tag">Chế độ Bức Vẽ · Minh họa ẩn dụ nghệ thuật</span>
      <h1>Cỗ Xe Đời Người &amp; Gốc Bonsai Dưới Nắng Bình Minh</h1>
      <p class="lead">Một bức tranh tĩnh lặng để bạn ngắm chậm vài giây: rễ bám sâu vào đá mới vững qua giông bão; bánh xe tròn đều mới đi trọn chặng đường xa.</p>
    </div>

    <div class="art-frame">
      <svg viewBox="0 0 1000 500" role="img" aria-label="Bức tranh Cỗ xe đời người và gốc bonsai vững vàng dưới nắng bình minh">
        <defs>
          <linearGradient id="skyGrad" x1="0%" y1="0%" x2="0%" y2="100%">
            <stop offset="0%" stop-color="#1E1B3A"/>
            <stop offset="45%" stop-color="#7C3A42"/>
            <stop offset="78%" stop-color="#D97736"/>
            <stop offset="100%" stop-color="#F6C46D"/>
          </linearGradient>
          <radialGradient id="sunGlow" cx="52%" cy="58%" r="36%">
            <stop offset="0%" stop-color="#FFF7D6" stop-opacity="1"/>
            <stop offset="35%" stop-color="#FCD34D" stop-opacity="0.85"/>
            <stop offset="100%" stop-color="#F59E0B" stop-opacity="0"/>
          </radialGradient>
          <linearGradient id="hillFar" x1="0%" y1="0%" x2="0%" y2="100%">
            <stop offset="0%" stop-color="#3B2A3E"/>
            <stop offset="100%" stop-color="#1C1929"/>
          </linearGradient>
          <linearGradient id="hillNear" x1="0%" y1="0%" x2="0%" y2="100%">
            <stop offset="0%" stop-color="#22322F"/>
            <stop offset="100%" stop-color="#0E1718"/>
          </linearGradient>
        </defs>

        <!-- Bầu trời bình minh -->
        <rect width="1000" height="500" fill="url(#skyGrad)"/>
        <circle cx="520" cy="295" r="240" fill="url(#sunGlow)"/>
        <circle cx="520" cy="290" r="68" fill="#FEF3C7"/>

        <!-- Đám mây mỏng -->
        <ellipse cx="260" cy="145" rx="95" ry="14" fill="#FDE68A" opacity="0.22"/>
        <ellipse cx="770" cy="128" rx="115" ry="16" fill="#FDE68A" opacity="0.2"/>
        <ellipse cx="640" cy="192" rx="70" ry="10" fill="#FDE68A" opacity="0.18"/>

        <!-- Dãy núi xa -->
        <path d="M0,335 Q160,245 310,305 T640,290 T1000,320 L1000,500 L0,500 Z" fill="url(#hillFar)"/>
        <!-- Đồi gần -->
        <path d="M0,375 Q240,320 490,370 T1000,355 L1000,500 L0,500 Z" fill="url(#hillNear)"/>

        <!-- Con đường uốn lượn ánh vàng -->
        <path d="M360,500 Q460,420 535,365 Q560,348 548,332 Q536,348 498,370 Q395,425 255,500 Z" fill="#D4AF37" opacity="0.45"/>

        <!-- Tảng đá & gốc bonsai bên trái -->
        <path d="M55,445 Q125,382 225,392 Q295,402 315,455 Q235,480 120,475 Z" fill="#2A2E35" stroke="#475569" stroke-width="2"/>
        <!-- Rễ bám sâu -->
        <path d="M168,402 Q145,425 110,444 M176,400 Q180,432 204,458 M160,400 Q120,408 92,424 M186,396 Q230,418 262,438" fill="none" stroke="#1E1410" stroke-width="8" stroke-linecap="round"/>
        <!-- Thân bonsai uốn thế bền bỉ -->
        <path d="M174,405 C165,355 215,332 195,282 C180,248 135,235 162,190 C176,168 212,166 232,146" fill="none" stroke="#241612" stroke-width="22" stroke-linecap="round"/>
        <path d="M192,312 C238,298 268,284 294,262" fill="none" stroke="#241612" stroke-width="11" stroke-linecap="round"/>
        <path d="M170,235 C128,225 96,210 74,195" fill="none" stroke="#241612" stroke-width="9" stroke-linecap="round"/>
        <!-- Tán lá xanh ngọc bonsai -->
        <ellipse cx="235" cy="138" rx="86" ry="34" fill="#065F46"/>
        <ellipse cx="235" cy="126" rx="68" ry="26" fill="#10B981" opacity="0.85"/>
        <ellipse cx="305" cy="252" rx="64" ry="24" fill="#065F46"/>
        <ellipse cx="305" cy="244" rx="48" ry="17" fill="#10B981" opacity="0.8"/>
        <ellipse cx="78" cy="186" rx="58" ry="22" fill="#065F46"/>
        <ellipse cx="78" cy="179" rx="44" ry="16" fill="#10B981" opacity="0.78"/>

        <!-- Cỗ xe đời người (bên phải trên dốc bình minh) -->
        <g transform="translate(650,312)">
          <!-- Đèn lồng nhỏ ấm áp -->
          <circle cx="118" cy="26" r="14" fill="#FDE68A" opacity="0.35"/>
          <rect x="113" y="20" width="10" height="12" rx="3" fill="#FDE68A"/>
          <!-- Thân xe -->
          <rect x="16" y="14" width="96" height="44" rx="12" fill="#1F1612" stroke="#D4AF37" stroke-width="2.5"/>
          <path d="M10,16 Q64,-12 118,16 Z" fill="#2A1D16" stroke="#D4AF37" stroke-width="2"/>
          <rect x="34" y="24" width="24" height="18" rx="4" fill="#FCD34D" opacity="0.72"/>
          <rect x="68" y="24" width="24" height="18" rx="4" fill="#FCD34D" opacity="0.72"/>
          <!-- Hai bánh xe tròn cân bằng -->
          <circle cx="34" cy="68" r="24" fill="none" stroke="#D4AF37" stroke-width="5"/>
          <circle cx="34" cy="68" r="6" fill="#D4AF37"/>
          <line x1="12" y1="68" x2="56" y2="68" stroke="#D4AF37" stroke-width="2"/>
          <line x1="34" y1="46" x2="34" y2="90" stroke="#D4AF37" stroke-width="2"/>
          <circle cx="98" cy="68" r="24" fill="none" stroke="#D4AF37" stroke-width="5"/>
          <circle cx="98" cy="68" r="6" fill="#D4AF37"/>
          <line x1="76" y1="68" x2="120" y2="68" stroke="#D4AF37" stroke-width="2"/>
          <line x1="98" y1="46" x2="98" y2="90" stroke="#D4AF37" stroke-width="2"/>
        </g>

        <!-- Chữ ký nghệ thuật -->
        <text x="965" y="476" text-anchor="end" fill="#FDE68A" font-family="Lora, Be Vietnam Pro, serif" font-size="16" opacity="0.85">DRHAODUONG · Bình Minh Thân Tâm Trí</text>
      </svg>
      <div class="art-caption">“Cỗ xe đời người đi xa nhờ nhịp bảo dưỡng nhỏ mỗi sáng; gốc bonsai đứng vững nhờ bộ rễ âm thầm ăn sâu qua nhiều mùa gió lớn.”</div>
    </div>

    <div class="grid-3">
      <div class="info-card">
        <h2>Ánh nắng bình minh</h2>
        <p>Mỗi sáng thức dậy là một cơ hội làm mới nhịp sống mà không cần đợi đến đầu tuần hay đầu năm.</p>
      </div>
      <div class="info-card">
        <h2>Bộ rễ bám đá</h2>
        <p>Những thói quen tĩnh tại âm thầm giúp bạn giữ bình tĩnh mỗi khi công việc hay gia đình có biến động.</p>
      </div>
      <div class="info-card">
        <h2>Hai bánh xe cân bằng</h2>
        <p>Đi quá nhanh dễ chao đảo; giữ nhịp đều giữa làm việc và nghỉ ngơi giúp hành trình dài trở nên nhẹ nhàng.</p>
      </div>
    </div>
  </section>

  <!-- CHẾ ĐỘ 5: SKETCHNOTE (Trang sổ tay viết tay Patrick Hand) -->
  <section id="view-sketch" class="mode-view hidden">
    <div class="sketch-board">
      <span class="tag" style="font-family:var(--font-body);background:#FEF3C7;color:#92400E;border-color:#D97706;">Chế độ Sketchnote · Trang ghi chép tay</span>
      <h1 style="margin-top:10px;">Ghi Nhanh 1 Trang: Soi Chiếu Thân – Tâm – Trí</h1>
      <p style="font-size:21px;margin:0;color:#4B5563;">Đọc chậm, khoanh tròn ý mình thấy cần nhất hôm nay — có thể bật nút “Bút Vẽ” bên dưới để tự đánh dấu ngay lên sổ!</p>

      <!-- Mũi tên dẫn hướng vẽ tay -->
      <svg viewBox="0 0 880 70" style="width:100%;height:auto;margin:14px 0 4px;" role="img" aria-label="Sơ đồ mũi tên dẫn hướng Sketchnote">
        <rect x="10" y="10" width="230" height="48" rx="24" fill="#FEF3C7" stroke="#78350F" stroke-width="2.5" stroke-dasharray="6 4"/>
        <text x="125" y="42" text-anchor="middle" fill="#7C2D12" font-family="Patrick Hand, Be Vietnam Pro, cursive" font-size="23">1. Soi 60 giây sáng</text>

        <path d="M250,34 Q285,14 316,34" fill="none" stroke="#78350F" stroke-width="3" stroke-linecap="round"/>
        <path d="M306,24 L318,35 L304,43" fill="none" stroke="#78350F" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>

        <rect x="326" y="10" width="230" height="48" rx="24" fill="#DCFCE7" stroke="#065F46" stroke-width="2.5" stroke-dasharray="6 4"/>
        <text x="441" y="42" text-anchor="middle" fill="#065F46" font-family="Patrick Hand, Be Vietnam Pro, cursive" font-size="23">2. Giữ nhịp 3 trục</text>

        <path d="M566,34 Q600,52 632,34" fill="none" stroke="#78350F" stroke-width="3" stroke-linecap="round"/>
        <path d="M621,26 L634,34 L622,45" fill="none" stroke="#78350F" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>

        <rect x="642" y="10" width="228" height="48" rx="24" fill="#E0F2FE" stroke="#075985" stroke-width="2.5" stroke-dasharray="6 4"/>
        <text x="756" y="42" text-anchor="middle" fill="#075985" font-family="Patrick Hand, Be Vietnam Pro, cursive" font-size="23">3. Chạm Ô 2 Kim Cương</text>
      </svg>

      <div class="sketch-grid">
        <div class="sticky sticky-yellow">
          <h3>★ Điều cốt lõi</h3>
          <div>Cỗ xe đời người không hỏng đột ngột. Đèn cạn dầu từ nhiều ngày mình mải chạy việc gấp mà quên dừng nghỉ.</div>
        </div>
        <div class="sticky sticky-green">
          <h3>✓ Làm ngay hôm nay</h3>
          <ul class="sketch-check">
            <li>☐ 1 ly nước ấm lúc thức dậy</li>
            <li>☐ 10 phút không chạm điện thoại</li>
            <li>☐ 30 phút việc quan trọng dài hạn</li>
            <li>☐ Ngủ sớm trước 22h30</li>
          </ul>
        </div>
        <div class="sticky sticky-blue">
          <h3>✎ Lời nhắc bản thân</h3>
          <div>“Đi chậm một nhịp để đi xa nhiều năm.” Giữ tay lái vững vàng, mỗi ngày tốt hơn một chút là đủ. — DRHAODUONG</div>
        </div>
      </div>
    </div>
  </section>
</main>

<!-- THANH ĐÁY HỢP NHẤT: phụ đề gọn + dải nút công cụ (không chồng chéo) -->
<div class="bottom-dock" role="region" aria-label="Thanh phụ đề và điều khiển học liệu 4D">
  <div class="dock-subtitle" id="subtitleBar">
    Đang ở chế độ <strong>Điện Ảnh 4D</strong> — chạm từng thẻ 3D để lật sang bản chất hoặc bấm chuyển đủ 5 chế độ phía trên.
  </div>
  <div class="dock-controls" role="toolbar">
    <button class="dock-btn" onclick="toggleSpeech()" id="btnSpeak">▶ Đọc Giọng AI</button>
    <button class="dock-btn" onclick="stopSpeech()">■ Dừng Đọc</button>
    <button class="dock-btn" onclick="toggleDraw()" id="btnDraw">✎ Bút Vẽ: Tắt</button>
    <button class="ink-dot" style="background:#D4AF37" onclick="setInk('#D4AF37')" title="Mực vàng kim"></button>
    <button class="ink-dot" style="background:#10B981" onclick="setInk('#10B981')" title="Mực xanh ngọc"></button>
    <button class="ink-dot" style="background:#EF4444" onclick="setInk('#EF4444')" title="Mực đỏ trầm"></button>
    <button class="dock-btn" onclick="clearCanvas()">Xóa nét vẽ</button>
    <button class="dock-btn" onclick="flipAll()">Lật tất cả thẻ</button>
  </div>
</div>

<script>
const NARRATION_TEXT = {json.dumps(narr_script, ensure_ascii=False)};

const MODE_LABELS = {{
  cinema: "Đang ở chế độ Điện Ảnh 4D — chạm từng thẻ 3D để lật từ lầm tưởng sang bản chất.",
  real: "Đang ở chế độ Chân Thực — xem nhịp sinh học 24 giờ và 4 thói quen dễ áp dụng mỗi ngày.",
  info: "Đang ở chế độ Infographic — sơ đồ 3 trụ cột Thân – Tâm – Trí và quy trình 3 bước trực quan.",
  art: "Đang ở chế độ Bức Vẽ — tranh minh họa ẩn dụ Cỗ xe đời người và gốc bonsai dưới nắng bình minh.",
  sketch: "Đang ở chế độ Sketchnote — sổ tay viết tay Patrick Hand, bật Bút Vẽ để khoanh trực tiếp!"
}};

function setFontSize(px) {{
  document.documentElement.style.setProperty('--fs', px + 'px');
  try {{ localStorage.setItem('drh_4d_fs', String(px)); }} catch (e) {{}}
  document.querySelectorAll('.fs-btn').forEach(b => b.classList.toggle('active', Number(b.dataset.fs) === Number(px)));
}}
(function() {{
  try {{
    const saved = parseInt(localStorage.getItem('drh_4d_fs') || '16', 10);
    if ([14, 16, 19].includes(saved)) setFontSize(saved);
  }} catch (e) {{}}
}})();

function setMode(mode, btn) {{
  document.body.className = 'mode-' + mode;
  ['cinema', 'real', 'info', 'art', 'sketch'].forEach(m => {{
    const el = document.getElementById('view-' + m);
    if (el) el.classList.toggle('hidden', m !== mode);
  }});
  document.querySelectorAll('.mode-btn').forEach(b => b.classList.toggle('active', b.dataset.mode === mode));
  const sub = document.getElementById('subtitleBar');
  if (sub && MODE_LABELS[mode]) sub.textContent = MODE_LABELS[mode];
  window.scrollTo({{ top: 0, behavior: 'smooth' }});
}}

function flipAll() {{
  // Nếu đang ở chế độ khác, chuyển về Điện Ảnh 4D để thấy ngay 3 thẻ 3D
  if (!document.body.classList.contains('mode-cinema')) {{
    setMode('cinema');
  }}
  const cards = document.querySelectorAll('.flip-card');
  const anyUnflipped = Array.from(cards).some(c => !c.classList.contains('flipped'));
  cards.forEach(c => c.classList.toggle('flipped', anyUnflipped));
  const grid = document.getElementById('cinemaFlipGrid');
  if (grid) grid.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
}}

// Giọng đọc AI tiếng Việt (Web Speech API)
let speaking = false;
function toggleSpeech() {{
  const sub = document.getElementById('subtitleBar');
  const btn = document.getElementById('btnSpeak');
  if (!('speechSynthesis' in window)) {{
    sub.textContent = 'Trình duyệt hiện tại chưa hỗ trợ đọc giọng nói trực tiếp.';
    return;
  }}
  if (speaking) {{
    stopSpeech();
    return;
  }}
  window.speechSynthesis.cancel();
  const utter = new SpeechSynthesisUtterance(NARRATION_TEXT);
  utter.lang = 'vi-VN';
  utter.rate = 0.94;
  utter.onstart = () => {{
    speaking = true;
    btn.textContent = '❚❚ Đang đọc...';
    sub.textContent = NARRATION_TEXT.slice(0, 150) + '...';
  }};
  utter.onboundary = (e) => {{
    if (typeof e.charIndex === 'number') {{
      const s = Math.max(0, e.charIndex - 20);
      sub.textContent = NARRATION_TEXT.slice(s, s + 145).trim();
    }}
  }};
  utter.onend = () => stopSpeech();
  utter.onerror = () => stopSpeech();
  window.speechSynthesis.speak(utter);
}}
function stopSpeech() {{
  if ('speechSynthesis' in window) window.speechSynthesis.cancel();
  speaking = false;
  document.getElementById('btnSpeak').textContent = '▶ Đọc Giọng AI';
}}

// Bút vẽ trực tiếp màn hình
const canvas = document.getElementById('drawCanvas');
const ctx = canvas.getContext('2d');
let drawEnabled = false, painting = false, ink = '#D4AF37';
function resizeCanvas() {{
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;
}}
window.addEventListener('resize', resizeCanvas);
resizeCanvas();

function toggleDraw() {{
  drawEnabled = !drawEnabled;
  canvas.classList.toggle('drawing', drawEnabled);
  const btn = document.getElementById('btnDraw');
  btn.textContent = drawEnabled ? '✎ Bút Vẽ: Bật' : '✎ Bút Vẽ: Tắt';
  btn.classList.toggle('active', drawEnabled);
}}
function setInk(c) {{ ink = c; }}
function clearCanvas() {{ ctx.clearRect(0, 0, canvas.width, canvas.height); }}

function getPos(e) {{
  if (e.touches && e.touches[0]) return {{ x: e.touches[0].clientX, y: e.touches[0].clientY }};
  return {{ x: e.clientX, y: e.clientY }};
}}
function startStroke(e) {{
  if (!drawEnabled) return;
  painting = true;
  const p = getPos(e);
  ctx.beginPath();
  ctx.moveTo(p.x, p.y);
}}
function moveStroke(e) {{
  if (!painting || !drawEnabled) return;
  e.preventDefault();
  const p = getPos(e);
  ctx.strokeStyle = ink;
  ctx.lineWidth = 4;
  ctx.lineCap = 'round';
  ctx.lineTo(p.x, p.y);
  ctx.stroke();
}}
function endStroke() {{ painting = false; }}

canvas.addEventListener('mousedown', startStroke);
canvas.addEventListener('mousemove', moveStroke);
window.addEventListener('mouseup', endStroke);
canvas.addEventListener('touchstart', startStroke, {{ passive: false }});
canvas.addEventListener('touchmove', moveStroke, {{ passive: false }});
window.addEventListener('touchend', endStroke);
</script>
</body>
</html>"""
    return nfc(doc)


def publish_post(
    title: str,
    group: str,
    summary: str,
    essence: str,
    example: str,
    application: str,
    cards: List[Dict],
    overwrite_slug: Optional[str] = None,
    hero_image_path: Optional[Path] = None,
) -> Path:
    now = dt.datetime.now().astimezone()
    if overwrite_slug:
        target_dir = POSTS_DIR / overwrite_slug
        target_dir.mkdir(parents=True, exist_ok=True)
        date_str = now.strftime("%d/%m/%Y %H:%M")
    else:
        slug = now.strftime("%Y-%m-%d-%H%M")
        target_dir = POSTS_DIR / slug
        suffix = 1
        while target_dir.exists():
            target_dir = POSTS_DIR / f"{slug}-{suffix:02d}"
            suffix += 1
        target_dir.mkdir(parents=True, exist_ok=True)
        date_str = now.strftime("%d/%m/%Y %H:%M")

    hero_src = ""
    if hero_image_path and Path(hero_image_path).exists():
        import shutil
        src_img = Path(hero_image_path)
        dst_img = target_dir / f"hero{src_img.suffix.lower()}"
        shutil.copy2(src_img, dst_img)
        hero_src = f"./{dst_img.name}"

    html_path = target_dir / "index.html"
    html_path.write_text(
        build_4d_html(title, group, summary, cards, essence, example, application, date_str, hero_image_src=hero_src),
        encoding="utf-8",
    )

    if not overwrite_slug:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        posts = []
        if POSTS_JSON.exists():
            try:
                posts = json.loads(POSTS_JSON.read_text(encoding="utf-8"))
            except Exception:
                posts = []
        entry = {
            "slug": target_dir.name,
            "title": nfc(title),
            "group": nfc(group),
            "summary": nfc(summary),
            "date": date_str,
            "url": f"./posts/{target_dir.name}/index.html",
            "author": "DRHAODUONG",
        }
        posts.insert(0, entry)
        POSTS_JSON.write_text(json.dumps(posts, ensure_ascii=False, indent=2), encoding="utf-8")
    try:
        sys.path.insert(0, str(ROOT_DIR / "scripts"))
        from sync_daily_report_d import mirror_files
        mirror_files([html_path])
    except Exception:
        pass
    return html_path


def main() -> int:
    parser = argparse.ArgumentParser(description="DRHAODUONG 4D HTML Lesson Publisher (No Overwrite)")
    parser.add_argument("--title", default="Ngủ không sâu, hay tỉnh giấc lúc 2–3 giờ sáng")
    parser.add_argument("--group", default="Thân")
    parser.add_argument(
        "--summary",
        default="Học liệu tương tác 4D giúp nam giới 35+ hiểu rõ gốc rễ tỉnh giấc lúc 2–3 giờ sáng và thiết lập nhịp hạ nhiệt sâu trước 22h00. Tác giả: DRHAODUONG.",
    )
    parser.add_argument("--overwrite-slug", default=None, help="Nâng cấp tại chỗ thư mục posts/<slug> đã tồn tại")
    parser.add_argument("--hero-image", default=None, help="Ảnh minh họa nhúng vào đầu bài giảng 4D (object-fit: contain)")
    args = parser.parse_args()

    cards = [
        {
            "front_title": "Thức giấc là cầm điện thoại lướt",
            "front_body": "Ánh sáng xanh và tin tức ban đêm kích hoạt não tỉnh táo trở lại rất nhanh.",
            "back_title": "Giữ phòng tối, thở chậm 4-7-8",
            "back_body": "Tránh ánh sáng xanh đánh thức não giữa đêm.",
        },
        {
            "front_title": "Làm việc sát giờ ngủ cho kịp",
            "front_body": "Não bộ vẫn giữ nhịp giao cảm cao khiến cơ thể khó bước vào giấc ngủ sâu.",
            "back_title": "Dừng việc trước 22h00, ngâm chân ấm",
            "back_body": "Giúp hệ thần kinh chuyển sang chế độ nghỉ sâu.",
        },
        {
            "front_title": "Cố ép mình phải ngủ ngay",
            "front_body": "Nằm nhìn đồng hồ và sốt ruột càng làm nhịp tim tăng và đầu óc căng thẳng.",
            "back_title": "Thả lỏng hai vai, đếm nhịp thở ra",
            "back_body": "Càng gồng ép não càng tỉnh; thả lỏng thì giấc ngủ tự về.",
        },
    ]

    path = publish_post(
        title=args.title,
        group=args.group,
        summary=args.summary,
        essence="Tỉnh giấc lúc 2–3 giờ sáng thường do hệ thần kinh giao cảm chưa hạ nhiệt vì ánh sáng màn hình và lo toan trước giờ ngủ, khiến nhịp sinh học bị đứt quãng đúng lúc cơ thể đang bảo dưỡng sâu.",
        example="Giống như cỗ xe chạy đường dài về đến bãi nhưng vẫn chưa tắt máy; đồng hồ nhiệt còn nóng nên quạt tản nhiệt cứ tự động quay suốt đêm.",
        application="Ngắt màn hình trước 22h00, ngâm chân nước ấm 10–15 phút, thở chậm nhịp 4-7-8 (hít 4s, giữ 7s, thở 8s) và giữ ánh sáng phòng ngủ dịu tối.",
        cards=cards,
        overwrite_slug=args.overwrite_slug,
        hero_image_path=Path(args.hero_image) if args.hero_image else None,
    )
    print(f"[OK] Đã xuất bài giảng HTML 4D (Unicode NFC, 5 chế độ thực thụ) -> {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
