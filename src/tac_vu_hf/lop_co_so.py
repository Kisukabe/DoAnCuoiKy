"""Khung mô-đun lớp cơ sở dùng chung, hệ thống ngoại lệ riêng và logging.

TODO (Bước 1): Tự triển khai theo lộ trình trong tai_lieu/TIEN_DO_TU_CODE_CLEAN_DATA.md:
1. Các lớp ngoại lệ riêng kế thừa từ Exception:
   LoiDuLieuError, BangRongError, ThieuCotError, CotToanThieuError, DuLieuKhongHopLeError.
2. Hàm thiet_lap_logger(...) dùng thư viện logging.
3. Lớp trừu tượng LopCoSo(ABC) với __init__, @property, __len__, __repr__, ghi_buoc(), @abstractmethod chay().
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class LopCoSo(ABC):
    """Khung tạm cho lớp trừu tượng cơ sở (sẽ hoàn thiện ở Bước 1)."""

    def __init__(self, cau_hinh: Any, logger: Any = None) -> None:
        self.cau_hinh = cau_hinh
        self.logger = logger

    @abstractmethod
    def chay(self, *args: Any, **kwargs: Any) -> Any:
        """Thực thi bước xử lý chính."""
        raise NotImplementedError
