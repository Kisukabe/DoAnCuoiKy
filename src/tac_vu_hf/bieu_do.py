"""Khung mô-đun trực quan hóa (Phần B) dành cho thành viên vẽ biểu đồ."""

from __future__ import annotations

from typing import Any

import pandas as pd

from .lop_co_so import LopCoSo


class VeBieuDoTacVu(LopCoSo):
    """Vẽ biểu đồ từ các bảng phân tích và lưu PNG ra ket_qua/hinh/."""

    def ve_ty_trong_theo_nam(self, bang: pd.DataFrame) -> None:
        """Câu 1: Stacked bar 100% theo năm và line chart top-10 tác vụ."""
        raise NotImplementedError("Thành viên trực quan triển khai tại đây.")

    def ve_so_sanh_nhom(self, bang: pd.DataFrame) -> None:
        """Câu 2: Grouped bar so sánh tỷ trọng downloads vs likes."""
        raise NotImplementedError("Thành viên trực quan triển khai tại đây.")

    def ve_ma_tran_noi_bat(self, bang: pd.DataFrame) -> None:
        """Câu 3: Ma trận 2 trục (log median downloads vs tốc độ tăng)."""
        raise NotImplementedError("Thành viên trực quan triển khai tại đây.")

    def chay(self, *args: Any, **kwargs: Any) -> None:
        self.logger.info("Bước bieu_do (Phần B) chưa được triển khai — bỏ qua.")
