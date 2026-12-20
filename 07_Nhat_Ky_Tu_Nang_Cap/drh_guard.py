# -*- coding: utf-8 -*-
"""
DRHAODUONG Empire V1000 — Trạm Kiểm Duyệt Ngôn Từ & An Toàn (drh_guard.py)
- Kiểm tra chuẩn Unicode NFC & 0 dấu tổ hợp rời.
- Quét & tô đỏ từ cấm y khoa / phóng đại từ 04_Cau_Hinh_Mo_Rong/forbidden_words.json.
- Kiểm tra sạch ký tự Markdown thô trên thành phẩm HTML.
- Tự tách đường dẫn (URL) khỏi thân bài mạng xã hội xuống Bình luận đầu tiên (First Comment).
- Hỗ trợ chốt chặn kiểm duyệt Human-in-the-Loop (--require-approval).
"""
import argparse
import html as html_lib
import json
import re
import sys
import unicodedata
from html.parser import HTMLParser
from pathlib import Path
from typing import Dict, List, Tuple

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ROOT_DIR = Path(__file__).resolve().parent.parent
FORBIDDEN_PATH = ROOT_DIR / "04_Cau_Hinh_Mo_Rong" / "forbidden_words.json"

COMBINING_MARKS_RE = re.compile(r"[\u0300-\u0303\u0309\u0323]")
URL_RE = re.compile(r"https?://[^\s<>\"'\)\]]+")

RAW_MD_PATTERNS = [
    (re.compile(r"(?m)^\s*#{1,6}\s+"), "Tiêu đề Markdown thô (# / ## / ###)"),
    (re.compile(r"\*\*[^*\n]{1,120}\*\*"), "In đậm Markdown thô (**...**)"),
    (re.compile(r"(?m)^\s*---\s*$"), "Đường kẻ phân cách Markdown thô (---)"),
]

RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RESET = "\033[0m"


class VisibleHTMLTextParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._skip = False
        self.chunks: List[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag.lower() in ("script", "style", "noscript", "code", "pre"):
            self._skip = True

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in ("script", "style", "noscript", "code", "pre"):
            self._skip = False

    def handle_data(self, data: str) -> None:
        if not self._skip:
            self.chunks.append(data)

    def get_text(self) -> str:
        return html_lib.unescape(" ".join(self.chunks))


def load_rules() -> Dict:
    with open(FORBIDDEN_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def extract_visible_text(path: Path, raw: str) -> Tuple[str, bool]:
    suffix = path.suffix.lower()
    if suffix in (".html", ".htm"):
        parser = VisibleHTMLTextParser()
        parser.feed(raw)
        return parser.get_text(), True
    if suffix == ".json":
        try:
            obj = json.loads(raw)
            collected: List[str] = []

            def walk(v):
                if isinstance(v, str):
                    # Skip file paths / URLs when scanning language
                    if not v.startswith(("http://", "https://", "./", "../", "python ", "powershell ")):
                        collected.append(v)
                elif isinstance(v, list):
                    for item in v:
                        walk(item)
                elif isinstance(v, dict):
                    for k, val in v.items():
                        if k not in ("url", "id", "command", "color", "base_url", "api_key_env", "path"):
                            walk(val)

            walk(obj)
            return "\n".join(collected), False
        except Exception:
            return raw, False
    return raw, False


def check_nfc(text: str) -> Tuple[bool, int]:
    is_nfc = text == unicodedata.normalize("NFC", text)
    combining_count = len(COMBINING_MARKS_RE.findall(text))
    return is_nfc and combining_count == 0, combining_count


def scan_forbidden_words(text: str, rules: Dict) -> List[Dict]:
    findings: List[Dict] = []
    lower_text = text.lower()

    for phrase in rules.get("exact_phrases", []):
        p = phrase.lower().strip()
        if not p:
            continue
        if p == "100%":
            pattern = re.compile(r"100\s*%", re.IGNORECASE)
        else:
            pattern = re.compile(rf"(?<!\w){re.escape(p)}(?!\w)", re.IGNORECASE)
        for m in pattern.finditer(text):
            start = max(0, m.start() - 18)
            end = min(len(text), m.end() + 18)
            findings.append({
                "term": m.group(0),
                "context": text[start:end].replace("\n", " ").strip(),
            })

    # Contextual check for standalone "trị" excluding safe compounds like "giá trị", "quản trị"
    safe_compounds = [c.lower() for c in rules.get("safe_compounds_for_tri", [])]
    masked = lower_text
    for comp in sorted(safe_compounds, key=len, reverse=True):
        masked = masked.replace(comp, " " * len(comp))

    for word in rules.get("contextual_words", []):
        w = word.lower().strip()
        if not w:
            continue
        pattern = re.compile(rf"(?<!\w){re.escape(w)}(?!\w)", re.IGNORECASE)
        for m in pattern.finditer(masked):
            start = max(0, m.start() - 18)
            end = min(len(text), m.end() + 18)
            findings.append({
                "term": text[m.start():m.end()],
                "context": text[start:end].replace("\n", " ").strip(),
            })

    return findings


def check_raw_markdown(visible_text: str) -> List[str]:
    issues = []
    for regex, label in RAW_MD_PATTERNS:
        if regex.search(visible_text):
            issues.append(label)
    return issues


def separate_links_to_first_comment(text: str, header: str = "BÌNH LUẬN ĐẦU TIÊN (FIRST COMMENT)") -> str:
    links = URL_RE.findall(text)
    if not links:
        return unicodedata.normalize("NFC", text)
    cleaned = URL_RE.sub("", text)
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
    unique_links = []
    for lk in links:
        if lk not in unique_links:
            unique_links.append(lk)
    comment_block = f"\n\n{header}\n" + "\n".join(f"- Tài nguyên tham khảo: {lk}" for lk in unique_links)
    return unicodedata.normalize("NFC", cleaned + comment_block)


def audit_file(path: Path, rules: Dict) -> bool:
    if not path.exists():
        print(f"{RED}[FAIL]{RESET} Không tìm thấy tệp: {path}")
        return False
    raw = path.read_text(encoding="utf-8")
    visible, is_html = extract_visible_text(path, raw)

    nfc_ok, combining_count = check_nfc(visible)
    forbidden = scan_forbidden_words(visible, rules)
    md_issues = check_raw_markdown(visible) if is_html else []

    ok = nfc_ok and len(forbidden) == 0 and len(md_issues) == 0
    if ok:
        print(f"{GREEN}[PASS]{RESET} {path} (NFC OK, 0 dấu rời, 0 từ cấm, 0 Markdown thô)")
        return True

    print(f"{RED}[FAIL]{RESET} {path}")
    if not nfc_ok:
        print(f"  - {RED}Lỗi Unicode NFC{RESET}: số dấu tổ hợp rời = {combining_count}")
    for f_item in forbidden:
        print(f"  - {RED}TỪ CẤM [{f_item['term']}]{RESET}: ...{f_item['context']}...")
    for issue in md_issues:
        print(f"  - {YELLOW}Markdown thô{RESET}: {issue}")
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="DRHAODUONG drh_guard.py — Trạm kiểm duyệt ngôn từ V1000")
    parser.add_argument("--check", nargs="+", help="Kiểm duyệt một hoặc nhiều tệp")
    parser.add_argument("--sanitize-post", help="Tách sạch link khỏi thân bài mạng xã hội xuống First Comment")
    parser.add_argument("--require-approval", action="store_true", help="Bật chốt chặn Human-in-the-Loop")
    args = parser.parse_args()

    rules = load_rules()

    if args.sanitize_post:
        p = Path(args.sanitize_post)
        raw = p.read_text(encoding="utf-8")
        header = rules.get("social_link_rule", {}).get("first_comment_header", "BÌNH LUẬN ĐẦU TIÊN (FIRST COMMENT)")
        sanitized = separate_links_to_first_comment(raw, header=header)
        out_path = p.with_name(p.stem + "_CLEAN" + p.suffix)
        out_path.write_text(sanitized, encoding="utf-8")
        print(f"{GREEN}[OK]{RESET} Đã tách link xuống bình luận đầu -> {out_path}")
        return 0

    if args.check:
        all_ok = True
        for target in args.check:
            p = Path(target)
            if not p.is_absolute():
                p = Path.cwd() / p
            if not audit_file(p, rules):
                all_ok = False
        if not all_ok:
            return 1
        if args.require_approval:
            ans = input("Đã vượt qua drh_guard.py. Bạn xác nhận cho phép xuất bản? (go/n): ").strip().lower()
            if ans not in ("go", "y", "yes", "ok"):
                print(f"{YELLOW}[HOLD]{RESET} Giữ trạng thái chờ duyệt (Human-in-the-Loop).")
                return 2
        return 0

    print("Sử dụng: python drh_guard.py --check <tệp1> [tệp2] | --sanitize-post <tệp>")
    return 0


if __name__ == "__main__":
    sys.exit(main())
