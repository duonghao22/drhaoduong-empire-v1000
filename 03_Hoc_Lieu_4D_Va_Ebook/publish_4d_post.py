# -*- coding: utf-8 -*-
"""
DRHAODUONG Empire V1000 — Bộ Xuất Bản Học Liệu HTML 4D Không Ghi Đè (publish_4d_post.py)
- Tự tạo thư mục mới posts/YYYY-MM-DD-HHMM/index.html (tuyệt đối không ghi đè bài cũ).
- Tự chèn thẻ bài mới lên đầu data/posts.json để trang chủ index.html hiển thị ngay.
- Đầy đủ 5 chế độ (Điện Ảnh 4D, Chân Thực, Infographic, Bức Vẽ, Sketchnote),
  bút vẽ trực tiếp màn hình, thẻ lật 3D Đỏ trầm -> Xanh ngọc, giọng đọc AI tiếng Việt
  và thanh phụ đề tách bạch không che nút đáy.
"""
import argparse
import datetime as dt
import html
import json
import sys
import unicodedata
from pathlib import Path
from typing import Dict, List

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


def build_4d_html(title: str, group: str, summary: str, cards: List[Dict], essence: str, example: str, application: str, date_str: str) -> str:
    cards_html = []
    for i, c in enumerate(cards, 1):
        cards_html.append(f"""
        <div class="flip-card" onclick="this.classList.toggle('flipped')" role="button" tabindex="0" aria-label="Lật thẻ {i}">
          <div class="flip-inner">
            <div class="flip-front">
              <span class="pill-front">Lầm tưởng #{i}</span>
              <h3>{html.escape(nfc(c['front_title']))}</h3>
              <p>{html.escape(nfc(c['front_body']))}</p>
              <span class="tap-hint">Chạm để lật sang bản chất</span>
            </div>
            <div class="flip-back">
              <span class="pill-back">Bản chất &amp; Ứng dụng #{i}</span>
              <h3>{html.escape(nfc(c['back_title']))}</h3>
              <p>{html.escape(nfc(c['back_body']))}</p>
              <span class="tap-hint">Chạm để lật lại</span>
            </div>
          </div>
        </div>""")

    narr_script = nfc(
        f"{title}. Bản chất: {essence}. Ví dụ: {example}. Ứng dụng: {application}. "
        + " ".join(f"{c['back_title']}: {c['back_body']}" for c in cards)
    )

    doc = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(nfc(title))} — Học Liệu 4D DRHAODUONG</title>
<style>
  :root {{
    --bg: #0B1120;
    --surface: #151C2C;
    --border: #27324A;
    --gold: #D4AF37;
    --emerald: #10B981;
    --crimson: #7F1D1D;
    --crimson-b: #B91C1C;
    --text: #F1F5F9;
    --muted: #94A3B8;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: 'Segoe UI', Arial, sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.65;
    padding-bottom: 168px;
    transition: background .35s, color .35s;
  }}
  /* 5 Chế độ hiển thị */
  body.mode-cinema {{ background: radial-gradient(circle at top, #172038 0%, #0B1120 65%); }}
  body.mode-real {{ background: #101622; --surface: #1B2435; }}
  body.mode-info {{ background: #0E1726; --surface: #132238; --gold: #38BDF8; }}
  body.mode-art {{ background: linear-gradient(135deg, #1B1525 0%, #0B1120 100%); --surface: #221B30; }}
  body.mode-sketch {{ background: #F8F4EA; color: #1E293B; --surface: #FFFDF7; --border: #CBD5E1; --text: #1E293B; --muted: #475569; }}

  header {{
    position: sticky; top: 0; z-index: 20;
    background: rgba(11, 17, 32, 0.92); backdrop-filter: blur(10px);
    border-bottom: 1px solid var(--border); padding: 12px 20px;
  }}
  body.mode-sketch header {{ background: rgba(248, 244, 234, 0.95); }}
  .top-row {{ max-width: 1120px; margin: 0 auto; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px; }}
  .brand {{ color: var(--gold); font-weight: 800; letter-spacing: .5px; text-decoration: none; }}
  .mode-bar {{ display: flex; flex-wrap: wrap; gap: 6px; }}
  button {{
    cursor: pointer; border: 1px solid var(--border); background: var(--surface); color: var(--text);
    padding: 7px 13px; border-radius: 999px; font-size: 13px; font-weight: 600; transition: .2s;
  }}
  button:hover, button.active {{ border-color: var(--gold); background: rgba(212,175,55,0.16); color: var(--gold); }}
  main {{ max-width: 1120px; margin: 28px auto; padding: 0 20px; }}
  .hero {{
    background: var(--surface); border: 1px solid var(--border); border-radius: 20px; padding: 28px;
    box-shadow: 0 18px 40px rgba(0,0,0,0.28); margin-bottom: 24px;
  }}
  .tag {{ display: inline-block; padding: 4px 12px; border-radius: 999px; background: rgba(16,185,129,0.16); color: var(--emerald); border: 1px solid rgba(16,185,129,0.4); font-size: 12px; font-weight: 700; }}
  h1 {{ font-family: Georgia, 'Times New Roman', serif; color: var(--gold); font-size: clamp(24px, 3.6vw, 38px); margin: 12px 0 10px; line-height: 1.25; }}
  .lead {{ color: var(--muted); font-size: 16px; margin: 0; }}
  .grid-3 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 16px; margin-bottom: 28px; }}
  .info-card {{ background: var(--surface); border: 1px solid var(--border); border-radius: 16px; padding: 20px; }}
  .info-card h2 {{ font-size: 16px; color: var(--emerald); margin: 0 0 8px; }}
  .section-title {{ color: var(--gold); font-family: Georgia, 'Times New Roman', serif; margin: 26px 0 14px; font-size: 22px; }}

  /* Thẻ lật 3D Đỏ trầm -> Xanh ngọc */
  .flip-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 18px; }}
  .flip-card {{ perspective: 1200px; min-height: 250px; cursor: pointer; }}
  .flip-inner {{ position: relative; width: 100%; height: 250px; transform-style: preserve-3d; transition: transform .65s cubic-bezier(.22,.8,.26,1); }}
  .flip-card.flipped .flip-inner {{ transform: rotateY(180deg); }}
  .flip-front, .flip-back {{
    position: absolute; inset: 0; backface-visibility: hidden; border-radius: 18px; padding: 22px;
    display: flex; flex-direction: column; justify-content: space-between;
    box-shadow: 0 14px 28px rgba(0,0,0,0.28);
  }}
  .flip-front {{ background: linear-gradient(145deg, #7F1D1D, #450A0A); border: 1px solid #B91C1C; color: #FEE2E2; }}
  .flip-back {{ background: linear-gradient(145deg, #065F46, #022C22); border: 1px solid #10B981; color: #ECFDF5; transform: rotateY(180deg); }}
  .pill-front, .pill-back {{ font-size: 11px; font-weight: 800; letter-spacing: .6px; text-transform: uppercase; opacity: .9; }}
  .flip-front h3, .flip-back h3 {{ margin: 6px 0; font-size: 19px; font-family: Georgia, 'Times New Roman', serif; }}
  .flip-front p, .flip-back p {{ margin: 0; font-size: 14px; opacity: .95; }}
  .tap-hint {{ font-size: 12px; opacity: .8; text-align: right; }}

  /* Bút vẽ trực tiếp màn hình */
  #drawCanvas {{ position: fixed; inset: 0; z-index: 40; pointer-events: none; }}
  #drawCanvas.drawing {{ pointer-events: auto; cursor: crosshair; }}

  /* Thanh phụ đề tách bạch KHÔNG che nút đáy */
  .subtitle-bar {{
    position: fixed; left: 50%; transform: translateX(-50%); bottom: 78px; z-index: 50;
    width: min(92vw, 920px); background: rgba(11, 17, 32, 0.94); border: 1px solid var(--gold);
    color: #F8FAFC; border-radius: 14px; padding: 10px 18px; font-size: 15px; text-align: center;
    box-shadow: 0 10px 26px rgba(0,0,0,0.4);
  }}
  .control-dock {{
    position: fixed; left: 0; right: 0; bottom: 0; z-index: 60;
    background: rgba(15, 23, 42, 0.96); border-top: 1px solid var(--border);
    padding: 12px 16px; display: flex; flex-wrap: wrap; justify-content: center; align-items: center; gap: 8px;
    min-height: 62px;
  }}
  .ink-dot {{ width: 22px; height: 22px; border-radius: 50%; padding: 0; border: 2px solid #fff; }}
  @media (max-width: 640px) {{
    body {{ padding-bottom: 210px; }}
    .subtitle-bar {{ bottom: 112px; font-size: 14px; }}
  }}
</style>
</head>
<body class="mode-cinema">
<canvas id="drawCanvas"></canvas>

<header>
  <div class="top-row">
    <a class="brand" href="../../index.html">← TRANG CHỦ DRHAODUONG V1000</a>
    <div class="mode-bar" role="group" aria-label="5 chế độ hiển thị">
      <button class="active" onclick="setMode('cinema', this)">Điện Ảnh 4D</button>
      <button onclick="setMode('real', this)">Chân Thực</button>
      <button onclick="setMode('info', this)">Infographic</button>
      <button onclick="setMode('art', this)">Bức Vẽ</button>
      <button onclick="setMode('sketch', this)">Sketchnote</button>
    </div>
  </div>
</header>

<main>
  <section class="hero">
    <span class="tag">{html.escape(nfc(group))} · {html.escape(date_str)} · DRHAODUONG</span>
    <h1>{html.escape(nfc(title))}</h1>
    <p class="lead">{html.escape(nfc(summary))}</p>
  </section>

  <section class="grid-3">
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
  </section>

  <h2 class="section-title">Thẻ lật 3D: Đỏ trầm (Lầm tưởng) → Xanh ngọc (Bản chất)</h2>
  <section class="flip-grid">
    {''.join(cards_html)}
  </section>
</main>

<div class="subtitle-bar" id="subtitleBar">
  Sẵn sàng đồng hành cùng bạn — bấm “Đọc Giọng AI” hoặc chạm vào từng thẻ 3D để học sâu hơn.
</div>

<div class="control-dock" role="toolbar" aria-label="Thanh điều khiển học liệu 4D">
  <button onclick="toggleSpeech()" id="btnSpeak">▶ Đọc Giọng AI</button>
  <button onclick="stopSpeech()">■ Dừng Đọc</button>
  <button onclick="toggleDraw()" id="btnDraw">✎ Bút Vẽ: Tắt</button>
  <button class="ink-dot" style="background:#D4AF37" onclick="setInk('#D4AF37')" title="Mực vàng kim"></button>
  <button class="ink-dot" style="background:#10B981" onclick="setInk('#10B981')" title="Mực xanh ngọc"></button>
  <button class="ink-dot" style="background:#EF4444" onclick="setInk('#EF4444')" title="Mực đỏ trầm"></button>
  <button onclick="clearCanvas()">Xóa nét vẽ</button>
  <button onclick="flipAll()">Lật tất cả thẻ</button>
</div>

<script>
const NARRATION_TEXT = {json.dumps(narr_script, ensure_ascii=False)};

function setMode(mode, btn) {{
  document.body.className = 'mode-' + mode;
  document.querySelectorAll('.mode-bar button').forEach(b => b.classList.remove('active'));
  if (btn) btn.classList.add('active');
}}

function flipAll() {{
  const cards = document.querySelectorAll('.flip-card');
  const anyUnflipped = Array.from(cards).some(c => !c.classList.contains('flipped'));
  cards.forEach(c => c.classList.toggle('flipped', anyUnflipped));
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
    sub.textContent = NARRATION_TEXT.slice(0, 145) + '...';
  }};
  utter.onboundary = (e) => {{
    if (typeof e.charIndex === 'number') {{
      const s = Math.max(0, e.charIndex - 20);
      sub.textContent = NARRATION_TEXT.slice(s, s + 135).trim();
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


def publish_post(title: str, group: str, summary: str, essence: str, example: str, application: str, cards: List[Dict]) -> Path:
    now = dt.datetime.now().astimezone()
    slug = now.strftime("%Y-%m-%d-%H%M")
    target_dir = POSTS_DIR / slug
    suffix = 1
    while target_dir.exists():
        target_dir = POSTS_DIR / f"{slug}-{suffix:02d}"
        suffix += 1
    target_dir.mkdir(parents=True, exist_ok=True)
    html_path = target_dir / "index.html"
    date_str = now.strftime("%d/%m/%Y %H:%M")
    html_path.write_text(
        build_4d_html(title, group, summary, cards, essence, example, application, date_str),
        encoding="utf-8",
    )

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
    return html_path


def main() -> int:
    parser = argparse.ArgumentParser(description="DRHAODUONG 4D HTML Lesson Publisher (No Overwrite)")
    parser.add_argument("--title", default="Bản Đồ 60 Giây Soi Chiếu Thân – Tâm – Trí")
    parser.add_argument("--group", default="Thân")
    parser.add_argument(
        "--summary",
        default="Học liệu tương tác 4D giúp bạn nhìn lại cỗ xe đời người, giữ gốc bonsai vững vàng giữa nhịp sống bận rộn.",
    )
    args = parser.parse_args()

    cards = [
        {
            "front_title": "Chờ mệt rã mới chịu nghỉ",
            "front_body": "Đợi ngọn đèn cạn dầu rồi mới tìm cách châm thêm khiến cơ thể phục hồi rất chậm.",
            "back_title": "Bảo dưỡng định kỳ mỗi ngày",
            "back_body": "Ngủ đủ giấc, thở chậm và đi bộ nhẹ giúp cỗ xe đời người vận hành êm ái dài lâu.",
        },
        {
            "front_title": "Làm nhiều việc gấp mới hiệu quả",
            "front_body": "Quay cuồng xử lý tin nhắn khiến cả ngày bận rộn nhưng phần cốt lõi vẫn đứng yên.",
            "back_title": "Ưu tiên Ô 2 Kim Cương",
            "back_body": "Dành 30 phút đầu ngày cho việc quan trọng nhưng chưa khẩn cấp: sức bền, gia đình, tri thức.",
        },
        {
            "front_title": "Càng lớn tuổi càng khó làm công nghệ",
            "front_body": "Nghĩ rằng tự động hóa chỉ dành cho người trẻ rành mã lệnh phức tạp.",
            "back_title": "Quy tắc 80–10–10 tinh gọn",
            "back_body": "Bạn giữ 10% ý định và 10% duyệt cuối; phần việc lặp lại ở giữa để hệ thống hỗ trợ.",
        },
    ]

    path = publish_post(
        title=args.title,
        group=args.group,
        summary=args.summary,
        essence="Cỗ xe đời người muốn đi xa bền bỉ cần ba đồng hồ sáng rõ: Thân vững, Tâm tĩnh và Trí thông.",
        example="Mỗi sáng thức dậy, trước khi mở mạng xã hội, hãy uống một ngụm nước ấm và tự chấm điểm ba trục từ 1 đến 10.",
        application="Chạm lật từng thẻ 3D bên dưới, bật bút vẽ để ghi chú trực tiếp hoặc bấm Đọc Giọng AI để nghe chậm trước giờ làm việc.",
        cards=cards,
    )
    print(f"[OK] Đã xuất bài giảng HTML 4D không ghi đè -> {path}")
    print(f"[OK] Đã cập nhật chỉ mục -> {POSTS_JSON}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
