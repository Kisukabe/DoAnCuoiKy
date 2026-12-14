"""Cấu hình dùng chung cho pytest: thêm thư mục gốc và thư mục src vào sys.path."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT_DIR / "src"
for directory in (ROOT_DIR, SRC_DIR):
    if str(directory) not in sys.path:
        sys.path.insert(0, str(directory))
