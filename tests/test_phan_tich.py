"""Kiểm thử mô-đun phân tích EDA (phan_tich.py)."""

from pathlib import Path

import pandas as pd
import pytest

from tac_vu_hf.cau_hinh import doc_cau_hinh
from tac_vu_hf.lam_sach import LamSachModels
from tac_vu_hf.nap import NapDuLieu
from tac_vu_hf.phan_tich import PhanTichTacVu


def _du_lieu_sach_mau():
    goc = Path(__file__).resolve().parent.parent
    ch = doc_cau_hinh(goc / "cau_hinh.yaml")
    df_raw = NapDuLieu(ch).doc_jsonl(goc / "tests" / "du_lieu_mau" / "models_mau.jsonl")
    kq = LamSachModels(ch).chay(df_raw, luu_ket_qua=False)
    return ch, kq


def test_khoi_tao_va_chay_khung_phan_tich():
    """Kiểm tra lớp PhanTichTacVu khởi tạo từ cấu hình và gọi chay() không lỗi."""
    ch, kq = _du_lieu_sach_mau()
    pt = PhanTichTacVu(ch)
    ket_qua = pt.chay(kq["models_clean"])
    assert isinstance(ket_qua, dict)


def test_giao_dien_phuong_thuc_cau_hoi_eda():
    """Xác nhận đủ 3 phương thức Câu 1, 2, 3 (cập nhật assertion khi hoàn thiện Phần B)."""
    ch, kq = _du_lieu_sach_mau()
    pt = PhanTichTacVu(ch)

    with pytest.raises(NotImplementedError):
        pt.ty_trong_theo_nam(kq["models_clean"])

    with pytest.raises(NotImplementedError):
        pt.so_sanh_hai_nhom(kq["models_top_downloads"], kq["models_top_likes"])

    with pytest.raises(NotImplementedError):
        pt.trung_vi_va_toc_do_tang(kq["models_clean"])

    assert isinstance(kq["models_clean"], pd.DataFrame)
