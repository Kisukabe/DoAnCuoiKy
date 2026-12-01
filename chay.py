"""Điểm vào duy nhất (Single Entrypoint) của chương trình theo Mục 5.3 DoAn_CuoiKy.pdf.

Cách gọi chuẩn:
    python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
    python chay.py --giai-doan nap
    python chay.py --giai-doan lam-sach
    python chay.py --giai-doan phan-tich
    python chay.py --giai-doan bieu-do
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Đảm bảo import được gói `tac_vu_hf` trong thư mục `src/`
ROOT_DIR = Path(__file__).resolve().parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))


def main() -> None:
    """Phân tích tham số dòng lệnh và điều phối các giai đoạn của pipeline."""
    parser = argparse.ArgumentParser(description="Chạy pipeline đồ án Tác vụ AI trên Hugging Face")
    parser.add_argument(
        "--giai-doan",
        choices=["nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca"],
        default="tat-ca",
        help="Chọn giai đoạn cần chạy trong pipeline.",
    )
    parser.add_argument(
        "--cau-hinh",
        default="cau_hinh.yaml",
        help="Đường dẫn tương đối tới tệp cấu hình YAML.",
    )
    args = parser.parse_args()
    print(f"[cho] Giai doan '{args.giai_doan}' (cau hinh: {args.cau_hinh}) se duoc noi sau khi hoan thien cac mo-dun.")


if __name__ == "__main__":
    main()
