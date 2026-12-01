"""Kiểm thử mô-đun trực quan hóa (bieu_do.py)."""

from pathlib import Path

import pandas as pd
import pytest

from tac_vu_hf.bieu_do import VeBieuDoTacVu
from tac_vu_hf.cau_hinh import doc_cau_hinh


def _doc_cau_hinh_goc():
    goc = Path(__file__).resolve().parent.parent
    return doc_cau_hinh(goc / "cau_hinh.yaml")


def test_khoi_tao_va_chay_khung_bieu_do():
    """Kiểm tra lớp VeBieuDoTacVu khởi tạo đúng cấu hình và chạy chay() an toàn."""
    ch = _doc_cau_hinh_goc()
    bd = VeBieuDoTacVu(ch)
    assert ch.duong_dan["hinh"].name == "hinh"
    assert bd.chay() is None


def test_giao_dien_phuong_thuc_ve_bieu_do():
    """Xác nhận đủ 3 phương thức vẽ biểu đồ (cập nhật kiểm tra file PNG khi hoàn thiện Phần B)."""
    ch = _doc_cau_hinh_goc()
    bd = VeBieuDoTacVu(ch)
    bang_rong = pd.DataFrame()

    with pytest.raises(NotImplementedError):
        bd.ve_ty_trong_theo_nam(bang_rong)

    with pytest.raises(NotImplementedError):
        bd.ve_so_sanh_nhom(bang_rong)

    with pytest.raises(NotImplementedError):
        bd.ve_ma_tran_noi_bat(bang_rong)
