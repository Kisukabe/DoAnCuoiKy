"""Khung mô-đun phân tích EDA (Phần B — Câu 1, 2, 3) dành cho thành viên EDA."""

from __future__ import annotations

from typing import Any

import pandas as pd

from .lop_co_so import LopCoSo


class PhanTichTacVu(LopCoSo):
    """Tổng hợp bảng số liệu trả lời Câu 1, Câu 2, Câu 3 và xuất ket_qua/bang/*.csv."""

    def ty_trong_theo_nam(self, df: pd.DataFrame) -> pd.DataFrame:
        """Câu 1: Pivot số lượng và tỷ trọng (%) theo task_group × year."""
        raise NotImplementedError("Thành viên EDA triển khai Câu 1 tại đây.")

    def so_sanh_hai_nhom(self, df_dl: pd.DataFrame, df_like: pd.DataFrame) -> pd.DataFrame:
        """Câu 2: So sánh cơ cấu tác vụ giữa top-N downloads và top-N likes."""
        raise NotImplementedError("Thành viên EDA triển khai Câu 2 tại đây.")

    def trung_vi_va_toc_do_tang(self, df: pd.DataFrame) -> pd.DataFrame:
        """Câu 3: Trung vị lượt tải và tốc độ tăng (proxy B1/B2/B3) theo tác vụ."""
        raise NotImplementedError("Thành viên EDA triển khai Câu 3 tại đây.")

    def chay(self, *args: Any, **kwargs: Any) -> dict[str, pd.DataFrame]:
        self.logger.info("Bước phan_tich (Phần B) chưa được triển khai — bỏ qua.")
        return {}
