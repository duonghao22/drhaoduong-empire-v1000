# -*- coding: utf-8 -*-
"""
DRHAODUONG Empire V1000 — Đường dẫn tắt tới bộ xuất bản học liệu HTML 4D.
Chuyển tiếp trực tiếp vào 03_Hoc_Lieu_4D_Va_Ebook/publish_4d_post.py để không nhân đôi mã nguồn.
"""
import importlib.util
import sys
from pathlib import Path

TARGET = Path(__file__).resolve().parent.parent / "03_Hoc_Lieu_4D_Va_Ebook" / "publish_4d_post.py"
spec = importlib.util.spec_from_file_location("publish_4d_post_canonical", TARGET)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

if __name__ == "__main__":
    sys.exit(module.main())
