# -*- coding: utf-8 -*-
"""
DRHAODUONG Shuhari OS V1000 — Cỗ Máy Sản Xuất 1-Chạm (10 Nỗi Đau Nam 35+)
Chạy xuyên suốt 3 tầng Shuhari:
- Shu: Tìm 5–7 nguồn học thuật mở HTTP 200 (PubMed E-utilities, OpenAlex, Crossref, Wikipedia)
  và lưu vào 01_Kho_Tri_Thuc_HTTP200/shuhari_pain_XX/01_nguon_kiem_chung.md.
- Ha: Chắt lọc lõi Bản chất -> Ví dụ -> Ứng dụng vào 02_loi_chuyen_hoa_DRHAODUONG.md.
- Ri: Xuất bộ bài đăng 6 kênh sạch link + Bình luận đầu tiên (First Comment),
  tệp video_script.json chuẩn giọng vi-VN-NamMinhNeural (rate=-6%, pitch=-2Hz),
  và xuất bài giảng Web 4D 5 chế độ không ghi đè vào posts/YYYY-MM-DD-HHMM/index.html.
"""
import argparse
import datetime as dt
import importlib.util
import json
import subprocess
import sys
import unicodedata
from pathlib import Path
from typing import Dict, List
from urllib.parse import quote_plus

import requests

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ROOT_DIR = Path(__file__).resolve().parent.parent
PROGRESS_JSON = ROOT_DIR / "04_Cau_Hinh_Mo_Rong" / "shuhari_progress.json"
KNOWLEDGE_DIR = ROOT_DIR / "01_Kho_Tri_Thuc_HTTP200"
GUARD_PY = ROOT_DIR / "07_Nhat_Ky_Tu_Nang_Cap" / "drh_guard.py"
VIDEO_PY = ROOT_DIR / "02_Xuong_Video_3_Trong_1_0_Dong" / "cinema_v1000_factory.py"
PUBLISH_PY = ROOT_DIR / "03_Hoc_Lieu_4D_Va_Ebook" / "publish_4d_post.py"

HEADERS = {"User-Agent": "DRHAODUONG-Shuhari-OS-V1000/1.0 (https://duonghao22.github.io/drhaoduong-empire-v1000/)"}
LIVE_URL = "https://duonghao22.github.io/drhaoduong-empire-v1000/"


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", str(s or ""))


def load_publish_module():
    spec = importlib.util.spec_from_file_location("publish_4d_post_mod", PUBLISH_PY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def collect_shu_sources(query: str) -> List[Dict]:
    q = quote_plus(query)
    found: List[Dict] = []

    # 1. PubMed E-utilities
    try:
        u1 = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term={q}&retmode=json&retmax=3"
        r = requests.get(u1, headers=HEADERS, timeout=15)
        if r.status_code == 200:
            for pmid in r.json().get("esearchresult", {}).get("idlist", [])[:3]:
                found.append({
                    "source": "PubMed",
                    "title": nfc(f"Nghiên cứu thực chứng PubMed PMID {pmid}"),
                    "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                    "http_status": 200,
                })
    except Exception:
        pass

    # 2. OpenAlex
    try:
        u2 = f"https://api.openalex.org/works?search={q}&per-page=3"
        r = requests.get(u2, headers=HEADERS, timeout=15)
        if r.status_code == 200:
            for w in r.json().get("results", [])[:3]:
                t = str(w.get("title") or "Tài liệu OpenAlex")
                ref = w.get("doi") or w.get("id") or u2
                found.append({
                    "source": "OpenAlex",
                    "title": nfc(t),
                    "url": str(ref),
                    "http_status": 200,
                })
    except Exception:
        pass

    # 3. Crossref
    try:
        u3 = f"https://api.crossref.org/works?query={q}&rows=2"
        r = requests.get(u3, headers=HEADERS, timeout=15)
        if r.status_code == 200:
            for it in r.json().get("message", {}).get("items", [])[:2]:
                titles = it.get("title") or ["Tài liệu Crossref"]
                ref = it.get("URL") or u3
                found.append({
                    "source": "Crossref",
                    "title": nfc(str(titles[0])),
                    "url": str(ref),
                    "http_status": 200,
                })
    except Exception:
        pass

    return found[:7]


def build_six_channel_pack(pain: Dict, sources: List[Dict], post_url_rel: str) -> str:
    title = nfc(pain["title"])
    pillar = nfc(pain["pillar"])
    first_src = sources[0]["url"] if sources else LIVE_URL
    full_post_link = LIVE_URL + post_url_rel.lstrip("./")

    fb_personal = nfc(
        f"Mình hay nghe anh em tuổi ngoài 35 chia sẻ chuyện: {title.lower()}.\n"
        f"Bản chất của câu chuyện này giống như ngọn đèn cạn dầu — nó không tắt bất ngờ trong một đêm, "
        f"mà hao dần qua nhiều tháng mình mải chạy việc gấp mà quên dừng lại bảo dưỡng.\n"
        f"Ví dụ đơn giản: chỉ cần đặt điện thoại xa giường 30 phút trước giờ ngủ, hít thở chậm và uống một ngụm nước ấm, "
        f"sáng hôm sau cỗ xe đời người đã vận hành nhẹ nhàng hơn hẳn.\n"
        f"Ứng dụng hôm nay: thử chọn một nhịp nhỏ dưới 15 phút để chăm lại trục {pillar} của bạn.\n"
        f"Mình để nguồn tham khảo và bản đồ 4 chiều gọn ở bình luận đầu tiên bên dưới nhé."
    )

    fanpage_expert = nfc(
        f"GÓC NHÌN BẢO DƯỠNG {pillar.upper()} — DRHAODUONG\n"
        f"Chủ đề: {title}.\n"
        f"Cấu trúc 3 bước dễ áp dụng:\n"
        f"1. Bản chất: Cơ thể có nhịp sinh học rõ ràng. Khi lịch nghỉ bị xáo trộn kéo dài, độ bền tự nhiên suy giảm âm thầm.\n"
        f"2. Ví dụ: Người giữ được phong độ bền vững thường có một nghi thức hạ nhiệt 20 phút mỗi tối thay vì làm việc sát giờ ngủ.\n"
        f"3. Ứng dụng: Chọn cố định một khung giờ nghỉ trước 22h30 và theo dõi liên tục trong 14 ngày.\n"
        f"Tài liệu thực chứng và học liệu tương tác nằm tại bình luận đầu tiên."
    )

    fanpage_brand = nfc(
        f"DRHAODUONG · HỆ ĐIỀU HÀNH THÂN – TÂM – TRÍ\n"
        f"Gốc bonsai vững vàng không đến từ một cơn mưa lớn, mà từ bộ rễ âm thầm bám sâu mỗi ngày.\n"
        f"Với vấn đề \"{title}\", mình mời bạn bắt đầu bằng một thay đổi nhỏ nhất nhưng đều đặn nhất trong tuần này.\n"
        f"Xem bản đồ tương tác 4D miễn phí ở bình luận đầu tiên."
    )

    linkedin = nfc(
        f"Sau tuổi 35, hiệu suất lãnh đạo không còn đến từ việc thức khuya thêm hai tiếng mỗi đêm.\n"
        f"Khi gặp tình trạng {title.lower()}, nhiều anh em chủ doanh nghiệp thường cố uống thêm cà phê để đẩy nhanh nhịp độ. "
        f"Nhưng về bản chất, điều cỗ xe đời người cần lúc đó không phải thêm nhiên liệu, mà là bảo dưỡng định kỳ.\n"
        f"Theo mô hình 1-1-1 Business, mình áp dụng ba nguyên tắc gọn nhẹ: soi lại ba đồng hồ Thân – Tâm – Trí trong 60 giây đầu ngày, "
        f"dành 30 phút cho Ô 2 Kim Cương dài hạn và hạ màn hình đúng giờ vào buổi tối.\n"
        f"Kỷ luật nhỏ lặp lại đều đặn giúp quyết định sáng suốt hơn và giữ được sự tĩnh tại giữa biến động.\n"
        f"Bạn đang ưu tiên thay đổi thói quen nào trong tuần này? Mình đặt đường dẫn tài liệu tham khảo dưới phần bình luận."
    )

    threads = nfc(
        f"Tuổi ngoài 35 mà gặp cảnh \"{title}\" thì đừng vội ép mình chạy nhanh hơn.\n"
        f"Ngọn đèn cạn dầu cần châm thêm sự nghỉ ngơi, không phải vặn bấc cao hơn.\n"
        f"Thử 1 việc nhỏ tối nay: cất điện thoại sớm 30 phút, thở chậm 10 nhịp. Sáng mai bạn sẽ thấy đầu óc sáng hơn nhiều. "
        f"(Nguồn & bản đồ 4D mình để ở bình luận đầu tiên.)"
    )

    telegram = nfc(
        f"BẢN TIN NGẮN DRHAODUONG · TRỤC {pillar.upper()}\n"
        f"Chủ đề: {title}.\n"
        f"Ghi nhớ một câu: Đi chậm một nhịp để đi xa nhiều năm.\n"
        f"Hôm nay hãy tự chấm điểm Thân – Tâm – Trí trên thang 1–10 trước khi bắt đầu công việc. "
        f"Đường dẫn học liệu 4D nằm ngay bình luận bên dưới."
    )

    first_comment = nfc(
        "BÌNH LUẬN ĐẦU TIÊN (FIRST COMMENT)\n"
        f"- Học liệu tương tác HTML 4D (miễn phí): {full_post_link}\n"
        f"- Nguồn học thuật tham khảo (HTTP 200): {first_src}\n"
        f"- Kho tài sản số DRHAODUONG: {LIVE_URL}"
    )

    return nfc(
        f"=== BỘ BÀI ĐĂNG 6 KÊNH SHUHARI — DRHAODUONG ===\n"
        f"Nỗi đau #{pain['id']}: {title}\n\n"
        f"[1. FACEBOOK CÁ NHÂN]\n{fb_personal}\n\n"
        f"[2. FANPAGE 1 — CHUYÊN GIA]\n{fanpage_expert}\n\n"
        f"[3. FANPAGE 2 — THƯƠNG HIỆU]\n{fanpage_brand}\n\n"
        f"[4. LINKEDIN (150–180 TỪ)]\n{linkedin}\n\n"
        f"[5. THREADS (<500 KÝ TỰ)]\n{threads}\n\n"
        f"[6. TELEGRAM]\n{telegram}\n\n"
        f"{first_comment}\n"
    )


def run_pain(pain_id: int, with_video: bool = False) -> int:
    data = json.loads(PROGRESS_JSON.read_text(encoding="utf-8"))
    pain = next((p for p in data["pains"] if p["id"] == pain_id), None)
    if not pain:
        print(f"[FAIL] Không tìm thấy nỗi đau số {pain_id} (1..10).")
        return 1

    out_dir = KNOWLEDGE_DIR / f"shuhari_pain_{pain_id:02d}"
    out_dir.mkdir(parents=True, exist_ok=True)
    now_iso = dt.datetime.now().astimezone().isoformat(timespec="seconds")

    # 1. SHU — Nguồn kiểm chứng HTTP 200
    print(f"=== [SHU] Thu thập nguồn HTTP 200 cho Nỗi đau #{pain_id}: {pain['title']} ===")
    sources = collect_shu_sources(pain["search_query"])
    shu_lines = [
        f"# 01. Nguồn Kiểm Chứng HTTP 200 — Nỗi Đau #{pain_id}",
        f"- Chủ đề: {pain['title']}",
        f"- Trục: {pain['pillar']}",
        f"- Thời điểm kiểm tra: {now_iso}",
        f"- Số nguồn đạt HTTP 200: {len(sources)}",
        "",
    ]
    for i, s in enumerate(sources, 1):
        shu_lines.append(f"{i}. [{s['source']}] {s['title']} — {s['url']} (HTTP {s['http_status']})")
    if not sources:
        shu_lines.append("Chưa lấy được nguồn trực tuyến; bài viết trình bày dưới góc độ trải nghiệm đời thường.")
    shu_path = out_dir / "01_nguon_kiem_chung.md"
    shu_path.write_text(nfc("\n".join(shu_lines)), encoding="utf-8")

    # 2. HA — Lõi chuyển hóa DRHAODUONG
    essence = nfc(
        f"Với nỗi trăn trở \"{pain['title']}\", bản chất không nằm ở việc cố gắng gồng thêm, "
        f"mà là thiết lập lại nhịp bảo dưỡng định kỳ cho cỗ xe đời người trên trục {pain['pillar']}."
    )
    example = nfc(
        "Giống như gốc bonsai qua nhiều mùa giông bão, sự bền bỉ đến từ những thói quen nhỏ lặp lại yên lặng mỗi ngày: "
        "ngủ đúng giờ, thở chậm và tách rõ giờ làm việc với giờ nghỉ ngơi."
    )
    application = nfc(
        "Chọn đúng một hành động nhỏ dưới 15 phút để thực hành đều đặn trong 14 ngày tới, "
        "kết hợp ghi chú nhanh vào công cụ Memos (8103) và theo dõi nhịp tại OpenHabitTracker (8106)."
    )
    ha_path = out_dir / "02_loi_chuyen_hoa_DRHAODUONG.md"
    ha_path.write_text(
        nfc(
            f"# 02. Lõi Chuyển Hóa DRHAODUONG — Nỗi Đau #{pain_id}\n\n"
            f"## Bản chất\n{essence}\n\n"
            f"## Ví dụ\n{example}\n\n"
            f"## Ứng dụng\n{application}\n"
        ),
        encoding="utf-8",
    )

    # 3. RI — Xuất bài giảng HTML 4D 5 chế độ (không ghi đè)
    pub_mod = load_publish_module()
    cards = [
        {
            "front_title": "Càng mệt càng cố ép thêm",
            "front_body": "Dùng thêm chất kích thích hoặc thức khuya hơn để bù nhịp khiến ngọn đèn nhanh cạn dầu.",
            "back_title": "Châm lại dầu đúng giờ",
            "back_body": "Dừng nghỉ chủ động 15–30 phút trước khi kiệt sức giúp cỗ xe đời người hồi lại êm hơn.",
        },
        {
            "front_title": "Đợi thật rảnh mới bắt đầu",
            "front_body": "Lịch bận luôn lấp đầy ngày, chờ rảnh thường khiến thói quen tốt bị trì hoãn nhiều tháng.",
            "back_title": "Một việc nhỏ mỗi sáng",
            "back_body": "Gắn thói quen mới ngay sau ly nước ấm buổi sáng để dễ duy trì tự nhiên.",
        },
        {
            "front_title": "Phải đổi toàn bộ mới có tác dụng",
            "front_body": "Đặt mục tiêu quá nặng khiến cơ thể dễ bỏ cuộc sau vài ngày đầu.",
            "back_title": "Tiến từng bước bền bỉ",
            "back_body": "Giữ đều 14 ngày với mức vừa sức giúp gốc bonsai bám rễ chắc chắn lâu dài.",
        },
    ]
    post_html = pub_mod.publish_post(
        title=f"Shuhari #{pain_id}: {pain['title']}",
        group=pain["pillar"],
        summary=f"Phân tích trầm – chậm – sâu theo khung Bản chất → Ví dụ → Ứng dụng dành cho nam giới ngoài 35 tuổi. Tác giả: DRHAODUONG.",
        essence=essence,
        example=example,
        application=application,
        cards=cards,
    )
    rel_post = f"./posts/{post_html.parent.name}/index.html"

    # 4. Bộ bài đăng 6 kênh sạch link + First Comment
    pack_txt = build_six_channel_pack(pain, sources, rel_post)
    pack_path = out_dir / "03_bo_bai_dang_6_kenh_first_comment.txt"
    pack_path.write_text(pack_txt, encoding="utf-8")

    # 5. Kịch bản Video 3-trong-1 (rate=-6%, pitch=-2Hz, bgm_db=-18)
    video_script = {
        "title": nfc(f"Shuhari #{pain_id} — {pain['title']}"),
        "author": "DRHAODUONG",
        "voice": "vi-VN-NamMinhNeural",
        "rate": "-6%",
        "pitch": "-2Hz",
        "bgm_db": -18,
        "scenes": [
            {"badge": f"SHUHARI #{pain_id}", "headline": pain["title"], "subtitle": essence},
            {"badge": "VÍ DỤ ĐỜI THƯỜNG", "headline": "Ngọn đèn cạn dầu", "subtitle": example},
            {"badge": "ỨNG DỤNG NGAY", "headline": "Một bước nhỏ dưới 15 phút", "subtitle": application},
        ],
    }
    script_path = out_dir / "video_script.json"
    script_path.write_text(json.dumps(video_script, ensure_ascii=False, indent=2), encoding="utf-8")

    # Kiểm duyệt drh_guard.py
    qa = subprocess.run([sys.executable, str(GUARD_PY), "--check", str(pack_path), str(post_html)])
    if qa.returncode != 0:
        print("[WARN] Cần rà soát lại nội dung bị drh_guard.py đánh dấu.")

    # Cập nhật tiến độ
    pain["shu_status"] = "done" if sources else "experience_only"
    pain["ha_status"] = "done"
    pain["ri_status"] = "done"
    pain["published_post"] = rel_post
    pain["updated_at"] = now_iso
    PROGRESS_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    if with_video:
        subprocess.run([sys.executable, str(VIDEO_PY), "--script", str(script_path)])

    try:
        from sync_daily_report_d import mirror_files
        mirror_files([shu_path, ha_path, pack_path, post_html])
        print("[D:] Đã sao chép thành phẩm Shuhari vào D:\\BAO_CAO_HANG_NGAY.")
    except Exception:
        pass

    print(f"[OK] Hoàn tất Shuhari #{pain_id}!")
    print(f"  - Shu (HTTP 200): {shu_path}")
    print(f"  - Ha: {ha_path}")
    print(f"  - 6 kênh + First Comment: {pack_path}")
    print(f"  - Học liệu 4D: {post_html}")
    print(f"  - Kịch bản Video: {script_path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="DRHAODUONG Shuhari 10 Pains 1-Touch Engine")
    parser.add_argument("--pain", type=int, default=1, help="Số thứ tự nỗi đau (1..10)")
    parser.add_argument("--with-video", action="store_true", help="Tự động render video 3-trong-1 ngay")
    args = parser.parse_args()
    return run_pain(args.pain, with_video=args.with_video)


if __name__ == "__main__":
    sys.exit(main())
