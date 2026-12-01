"""Cấu hình dùng chung cho pytest: tự động thêm thư mục src/ vào sys.path."""

import sys
from pathlib import Path

# Thêm đường dẫn tương đối tới thư mục src/ để chạy `pytest -q` trực tiếp từ thư mục gốc
SRC_DIR = Path(__file__).resolve().parent.parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))
