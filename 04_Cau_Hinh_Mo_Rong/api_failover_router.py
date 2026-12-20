# -*- coding: utf-8 -*-
"""
DRHAODUONG Empire V1000 — Bộ điều tuyến Đa API Dự phòng (Auto-Failover Router)
Tự động chuyển đổi giữa Gemini -> DeepSeek -> Claude -> OpenAI -> Groq khi gặp giới hạn tốc độ.
Chỉ đọc khóa từ biến môi trường (os.environ); không lưu khóa bí mật trong mã nguồn.
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests

CONFIG_PATH = Path(__file__).resolve().parent / "api_bridge.json"
STATE_PATH = Path(__file__).resolve().parent / ".failover_state.json"


def load_config() -> Dict[str, Any]:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def load_state() -> Dict[str, float]:
    if STATE_PATH.exists():
        try:
            with open(STATE_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_state(state: Dict[str, float]) -> None:
    try:
        with open(STATE_PATH, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2)
    except Exception:
        pass


def get_available_providers(tier: str = "light") -> List[Dict[str, Any]]:
    cfg = load_config()
    state = load_state()
    now = time.time()
    providers = sorted(cfg.get("providers", []), key=lambda p: p.get("priority", 99))
    ready = []
    for p in providers:
        if not p.get("enabled", True):
            continue
        pid = p["id"]
        if state.get(pid, 0) > now:
            continue
        has_key = bool(os.environ.get(p["api_key_env"], "").strip())
        ready.append({
            "id": pid,
            "name": p["name"],
            "model": p["models"].get(tier, p["models"].get("light")),
            "api_key_env": p["api_key_env"],
            "configured": has_key,
            "free_tier": p.get("free_tier", False),
            "base_url": p["base_url"],
        })
    return ready


def mark_cooldown(provider_id: str, seconds: int) -> None:
    state = load_state()
    state[provider_id] = time.time() + seconds
    save_state(state)


def chat_completion(prompt: str, tier: str = "light", system: str = "") -> Dict[str, Any]:
    cfg = load_config()
    cooldown = int(cfg.get("cooldown_seconds", 90))
    providers = get_available_providers(tier=tier)
    errors = []

    for p in providers:
        key = os.environ.get(p["api_key_env"], "").strip()
        if not key:
            errors.append(f"{p['id']}: chưa đặt biến môi trường {p['api_key_env']}")
            continue
        try:
            if p["id"] == "claude":
                headers = {
                    "x-api-key": key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                }
                payload = {
                    "model": p["model"],
                    "max_tokens": 1024,
                    "system": system or "Bạn là trợ lý thương hiệu DRHAODUONG.",
                    "messages": [{"role": "user", "content": prompt}],
                }
                resp = requests.post(p["base_url"], headers=headers, json=payload, timeout=30)
                if resp.status_code in (429, 500, 502, 503, 529):
                    mark_cooldown(p["id"], cooldown)
                    errors.append(f"{p['id']}: HTTP {resp.status_code}, chuyển nhà cung cấp kế tiếp")
                    continue
                resp.raise_for_status()
                data = resp.json()
                text = data["content"][0]["text"]
                return {"ok": True, "provider": p["id"], "model": p["model"], "text": text}
            else:
                headers = {
                    "Authorization": f"Bearer {key}",
                    "Content-Type": "application/json",
                }
                messages = []
                if system:
                    messages.append({"role": "system", "content": system})
                messages.append({"role": "user", "content": prompt})
                payload = {"model": p["model"], "messages": messages, "temperature": 0.4}
                resp = requests.post(p["base_url"], headers=headers, json=payload, timeout=30)
                if resp.status_code in (429, 500, 502, 503):
                    mark_cooldown(p["id"], cooldown)
                    errors.append(f"{p['id']}: HTTP {resp.status_code}, chuyển nhà cung cấp kế tiếp")
                    continue
                resp.raise_for_status()
                data = resp.json()
                text = data["choices"][0]["message"]["content"]
                return {"ok": True, "provider": p["id"], "model": p["model"], "text": text}
        except Exception as exc:
            mark_cooldown(p["id"], cooldown)
            errors.append(f"{p['id']}: {exc}")

    return {"ok": False, "provider": None, "model": None, "errors": errors}


def main() -> int:
    parser = argparse.ArgumentParser(description="DRHAODUONG Multi-AI Auto-Failover Router")
    parser.add_argument("--status", action="store_true", help="Kiểm tra trạng thái chuỗi dự phòng")
    parser.add_argument("--tier", choices=["light", "heavy"], default="light")
    args = parser.parse_args()

    if args.status:
        providers = get_available_providers(args.tier)
        print(f"=== CHUỖI DỰ PHÒNG ĐA AI ({args.tier.upper()}) — DRHAODUONG V1000 ===")
        for p in providers:
            flag = "SẴN SÀNG" if p["configured"] else f"CHỜ {p['api_key_env']}"
            tier_tag = "0đ" if p["free_tier"] else "API"
            print(f"- {p['name']} [{p['model']}] ({tier_tag}) -> {flag}")
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
