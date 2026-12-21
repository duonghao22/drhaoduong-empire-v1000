# -*- coding: utf-8 -*-
"""
DRHAODUONG Shuhari OS V1000 — Bộ Tự Tiến Hóa & Săn Tri Thức HTTP 200 (self_evolver.py)
- Tự chạy clean_before_run.ps1 đóng Zalo chạy ngầm & giải phóng RAM (trừ khi truyền --skip-clean).
- Quét 4 nguồn học thuật mở miễn phí (PubMed E-utilities, OpenAlex, Crossref, Wikipedia VI) kiểm chứng HTTP 200.
- Xuất bản tin tri thức sáng vào 01_Kho_Tri_Thuc_HTTP200/.
- Tự dọn tệp rác *.tmp, sao lưu toàn bộ 04_Cau_Hinh_Mo_Rong/*.json (gồm shuhari_progress.json).
- Đọc nhật ký đo lường 1h–12h–24h (publish_metrics_log.json) và ghi bài học cải tiến mới vào GEMINI.md.
"""
import argparse
import datetime as dt
import html
import json
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path
from typing import Dict, List

import requests

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ROOT_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_DIR = ROOT_DIR / "01_Kho_Tri_Thuc_HTTP200"
CONFIG_DIR = ROOT_DIR / "04_Cau_Hinh_Mo_Rong"
LOG_DIR = ROOT_DIR / "07_Nhat_Ky_Tu_Nang_Cap"
BACKUP_ROOT = LOG_DIR / "backups"
HISTORY_JSON = LOG_DIR / "nhat_ky_tu_hoc_ai.json"
METRICS_JSON = LOG_DIR / "publish_metrics_log.json"
CLEAN_PS1 = LOG_DIR / "clean_before_run.ps1"
GEMINI_MD = LOG_DIR / "GEMINI.md"

HEADERS = {"User-Agent": "DRHAODUONG-Shuhari-OS-V1000/1.0 (https://duonghao22.github.io/drhaoduong-empire-v1000/)"}

SOURCES = [
    {
        "name": "PubMed E-utilities — Giấc ngủ & sinh lực nam 35+",
        "domain": "Thân",
        "url": "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term=men+sleep+vitality&retmode=json&retmax=3",
    },
    {
        "name": "OpenAlex — Nghiên cứu giấc ngủ & tuổi thọ",
        "domain": "Thân",
        "url": "https://api.openalex.org/works?search=sleep+longevity+executive+health&per-page=3",
    },
    {
        "name": "Crossref — Thói quen & tâm trí tĩnh tại",
        "domain": "Tâm",
        "url": "https://api.crossref.org/works?query=mindfulness+stress+resilience&rows=3",
    },
    {
        "name": "Wikipedia VI — Tư duy hệ thống",
        "domain": "Trí",
        "url": "https://vi.wikipedia.org/api/rest_v1/page/summary/T%C6%B0_duy_h%E1%BB%87_th%E1%BB%91ng",
    },
]


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text or "")


def run_ram_cleanup() -> None:
    if CLEAN_PS1.exists() and sys.platform == "win32":
        print("[INFO] Đang chạy clean_before_run.ps1 để giải phóng RAM...")
        subprocess.run(["powershell", "-ExecutionPolicy", "Bypass", "-File", str(CLEAN_PS1)])


def check_sources() -> List[Dict]:
    results = []
    for src in SOURCES:
        item = {
            "name": nfc(src["name"]),
            "domain": nfc(src["domain"]),
            "url": src["url"],
            "status_code": 0,
            "http_ok": False,
            "highlights": [],
        }
        try:
            r = requests.get(src["url"], headers=HEADERS, timeout=15)
            item["status_code"] = r.status_code
            item["http_ok"] = r.status_code == 200
            if r.status_code == 200:
                data = r.json()
                if "esearchresult" in data:
                    ids = data["esearchresult"].get("idlist", [])
                    for pmid in ids[:3]:
                        item["highlights"].append({
                            "title": nfc(f"PubMed PMID {pmid}"),
                            "meta": "PubMed",
                            "ref": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                        })
                elif "results" in data:
                    for w in data["results"][:3]:
                        title = w.get("title") or "Tài liệu học thuật"
                        year = w.get("publication_year") or ""
                        doi = w.get("doi") or ""
                        item["highlights"].append({"title": nfc(str(title)), "meta": str(year), "ref": doi})
                elif "message" in data and "items" in data["message"]:
                    for w in data["message"]["items"][:3]:
                        titles = w.get("title") or ["Nghiên cứu Crossref"]
                        doi = w.get("URL") or w.get("DOI") or ""
                        item["highlights"].append({"title": nfc(str(titles[0])), "meta": "Crossref", "ref": doi})
                elif "extract" in data:
                    extract = str(data.get("extract", ""))[:220]
                    item["highlights"].append({
                        "title": nfc(str(data.get("title", "Wikipedia"))),
                        "meta": nfc(extract),
                        "ref": data.get("content_urls", {}).get("desktop", {}).get("page", src["url"]),
                    })
        except Exception as exc:
            item["error"] = str(exc)
        results.append(item)
    return results


def analyze_metrics() -> str:
    if not METRICS_JSON.exists():
        return "Chưa có dữ liệu đo lường 1h–12h–24h."
    try:
        payload = json.loads(METRICS_JSON.read_text(encoding="utf-8"))
        entries = payload.get("entries", [])
        if not entries:
            return "Nhật ký đo lường trống."
        best = max(
            entries,
            key=lambda e: int(e.get("metrics", {}).get("24h", {}).get("saves", 0)),
        )
        saves24 = best.get("metrics", {}).get("24h", {}).get("saves", 0)
        return nfc(
            f"Kênh nổi bật 24h: {best.get('channel')} ({best.get('slot')}) đạt {saves24} lượt lưu — "
            f"ưu tiên nhân bản cấu trúc chủ đề '{best.get('topic')}'."
        )
    except Exception as exc:
        return f"Không đọc được nhật ký đo lường: {exc}"


def backup_configs(today_str: str) -> int:
    dst = BACKUP_ROOT / today_str
    dst.mkdir(parents=True, exist_ok=True)
    count = 0
    for jf in CONFIG_DIR.glob("*.json"):
        shutil.copy2(jf, dst / jf.name)
        count += 1
    return count


def cleanup_temp_files() -> int:
    removed = 0
    for tmp in ROOT_DIR.rglob("*.tmp"):
        try:
            tmp.unlink()
            removed += 1
        except Exception:
            pass
    return removed


def write_digest(today_str: str, now_iso: str, results: List[Dict], metric_insight: str) -> Path:
    KNOWLEDGE_DIR.mkdir(parents=True, exist_ok=True)
    json_path = KNOWLEDGE_DIR / f"ban_tin_tri_thuc_{today_str}.json"
    html_path = KNOWLEDGE_DIR / f"ban_tin_tri_thuc_{today_str}.html"

    payload = {
        "generated_at": now_iso,
        "owner": "DRHAODUONG",
        "sources_total": len(results),
        "sources_http200": sum(1 for r in results if r["http_ok"]),
        "metric_insight_24h": metric_insight,
        "results": results,
    }
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    sections_html = []
    for r in results:
        badge = "HTTP 200" if r["http_ok"] else f"MÃ {r['status_code']}"
        bcolor = "#10B981" if r["http_ok"] else "#EF4444"
        items_li = "".join(
            f"<li><strong>{html.escape(h['title'])}</strong> <span style='color:#94A3B8'>({html.escape(h['meta'])})</span></li>"
            for h in r["highlights"]
        ) or "<li>Đang chờ lần cập nhật kế tiếp.</li>"
        sections_html.append(
            f"<section class='card'>"
            f"<div class='row'><h2>{html.escape(r['domain'])} · {html.escape(r['name'])}</h2>"
            f"<span class='badge' style='background:{bcolor}22;color:{bcolor};border:1px solid {bcolor}'>{badge}</span></div>"
            f"<ul>{items_li}</ul></section>"
        )

    doc = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Bản Tin Tri Thức Shuhari {today_str} — DRHAODUONG</title>
<style>
*{{box-sizing:border-box}}
body{{margin:0;background:#0B1120;color:#E2E8F0;font-family:'Segoe UI',Arial,sans-serif;padding:32px;line-height:1.6}}
main{{max-width:920px;margin:0 auto}}
h1{{color:#D4AF37;margin-bottom:6px}}
.meta{{color:#94A3B8;margin-bottom:20px}}
.insight{{background:#064E3B;border:1px solid #10B981;border-radius:12px;padding:14px 18px;margin-bottom:20px;color:#ECFDF5}}
.card{{background:#151C2C;border:1px solid #263148;border-radius:14px;padding:20px;margin-bottom:16px}}
.row{{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}}
h2{{font-size:18px;margin:0;color:#F8FAFC}}
.badge{{font-size:12px;font-weight:700;padding:4px 10px;border-radius:999px}}
ul{{margin:12px 0 0 18px;padding:0}}
li{{margin-bottom:8px}}
footer{{margin-top:28px;color:#64748B;font-size:13px;text-align:center}}
</style>
</head>
<body>
<main>
<h1>Bản Tin Tri Thức Shuhari — {today_str}</h1>
<p class="meta">Tác giả &amp; bản quyền: DRHAODUONG · Tổng hợp tự động lúc {now_iso}</p>
<div class="insight"><strong>Bài học đo lường 1h–12h–24h:</strong> {html.escape(metric_insight)}</div>
{''.join(sections_html)}
<footer>Tài liệu tham khảo học thuật mở phục vụ trục Thân – Tâm – Trí · DRHAODUONG</footer>
</main>
</body>
</html>"""
    html_path.write_text(nfc(doc), encoding="utf-8")
    return json_path


def append_logs(today_str: str, now_iso: str, http200_count: int, total: int, backups: int, removed_tmp: int, metric_insight: str) -> None:
    history = []
    if HISTORY_JSON.exists():
        try:
            history = json.loads(HISTORY_JSON.read_text(encoding="utf-8"))
        except Exception:
            history = []
    entry = {
        "timestamp": now_iso,
        "event": "self_evolver_shuhari_run",
        "author": "DRHAODUONG",
        "summary": nfc(
            f"Quét {http200_count}/{total} nguồn HTTP 200, sao lưu {backups} tệp cấu hình, "
            f"dọn {removed_tmp} tệp tạm. {metric_insight}"
        ),
        "http200_checked": http200_count,
        "status": "OK" if http200_count > 0 else "WARN",
    }
    history.append(entry)
    HISTORY_JSON.write_text(json.dumps(history[-100:], ensure_ascii=False, indent=2), encoding="utf-8")

    if GEMINI_MD.exists():
        md_line = nfc(
            f"\n- **{today_str} ({now_iso[11:16]}):** Tự tiến hóa Shuhari OS — "
            f"{http200_count}/{total} nguồn HTTP 200, sao lưu {backups} cấu hình, dọn {removed_tmp} tệp tạm. "
            f"Bài học 24h: {metric_insight}\n"
        )
        with open(GEMINI_MD, "a", encoding="utf-8") as f:
            f.write(md_line)


def main() -> int:
    parser = argparse.ArgumentParser(description="DRHAODUONG Shuhari OS V1000 Self-Evolver")
    parser.add_argument("--skip-clean", action="store_true", help="Bỏ qua bước đóng tiến trình nền Zalo")
    args = parser.parse_args()

    now = dt.datetime.now().astimezone()
    today_str = now.strftime("%Y-%m-%d")
    now_iso = now.isoformat(timespec="seconds")

    print(f"=== DRHAODUONG SHUHARI OS V1000 SELF-EVOLVER ({now_iso}) ===")
    if not args.skip_clean:
        run_ram_cleanup()

    results = check_sources()
    http200_count = sum(1 for r in results if r["http_ok"])
    metric_insight = analyze_metrics()
    digest_path = write_digest(today_str, now_iso, results, metric_insight)
    backups = backup_configs(today_str)
    removed_tmp = cleanup_temp_files()
    append_logs(today_str, now_iso, http200_count, len(results), backups, removed_tmp, metric_insight)
    try:
        sys.path.insert(0, str(ROOT_DIR / "scripts"))
        from sync_daily_report_d import mirror_files
        digest_html = digest_path.with_suffix(".html")
        mirror_files([digest_path, digest_html], date_str=today_str)
    except Exception:
        pass

    print(f"[OK] Nguồn HTTP 200: {http200_count}/{len(results)}")
    print(f"[OK] Bản tin sáng: {digest_path}")
    print(f"[OK] Sao lưu cấu hình: {backups} tệp | Dọn tệp tạm: {removed_tmp}")
    print(f"[OK] Bài học 24h: {metric_insight}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
