"""Kiểm thử trực quan hóa độc lập, không cần mạng hoặc dữ liệu thật."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # Không mở cửa sổ GUI khi chạy pytest.
import pandas as pd
import pytest
from PIL import Image

from src.tac_vu_hf.bieu_do import VeBieuDoTacVu, ve_bieu_do
from src.tac_vu_hf.lop_co_so import BangRongError, ThieuCotError


@pytest.fixture
def models():
    return pd.DataFrame({
        "year": [2022, 2022, 2025, 2025],
        "task": ["text-generation", "image-classification"] * 2,
        "task_group": ["NLP", "Computer Vision"] * 2,
        "downloads": [10, 20, 30, 40],
        "likes": [1, 3, 2, 5],
    })


def kiem_tra_png(paths: list[Path], thu_muc: Path, so_hinh: int):
    assert len(paths) == so_hinh
    assert len(set(paths)) == so_hinh
    for path in paths:
        assert path.parent.resolve() == thu_muc.resolve()
        assert path.suffix == ".png" and path.stat().st_size > 0
        with Image.open(path) as img:
            assert img.format == "PNG"
            img.verify()


def test_ve_bieu_do(models, tmp_path):
    truoc = models.copy(deep=True)
    kiem_tra_png(ve_bieu_do(models, tmp_path), tmp_path, 6)
    pd.testing.assert_frame_equal(models, truoc)


def test_bang_rong(tmp_path):
    with pytest.raises(BangRongError):
        ve_bieu_do(pd.DataFrame(), tmp_path)
    assert not list(tmp_path.glob("*.png"))


def test_thieu_cot(models, tmp_path):
    with pytest.raises(ThieuCotError):
        ve_bieu_do(models.drop(columns="downloads"), tmp_path)
    assert not list(tmp_path.glob("*.png"))


def test_chay_day_du(models, tmp_path):
    c1 = pd.DataFrame({"year": [2022, 2022, 2025, 2025],
        "task_group": models.task_group, "so_luong": [1]*4,
        "ty_trong_pct": [50.0]*4})
    c2 = pd.DataFrame({"task_group": ["NLP", "Computer Vision"],
        "downloads_share_pct": [40., 60.], "likes_share_pct": [60., 40.],
        "chenh_lech_pp": [-20., 20.]})
    c3 = pd.DataFrame({"task": ["text-generation", "image-classification"],
        "median_log_downloads": [2., 3.], "B2_median_downloads_per_month": [10., 20.],
        "quadrant": ["Ngach", "Noi bat"], "rank_final": [2, 1],
        "median_downloads": [20., 30.], "B1_cagr_pct": [10., 20.],
        "rank_sau_loai": [1, 2]})
    top = c1.assign(task=models.task)
    quy = top.assign(quarter=["2022Q1", "2022Q1", "2025Q1", "2025Q1"])
    cac_bang = {
        "cau1_ty_trong_top15_task_theo_nam": top,
        "cau1_ty_trong_theo_quy": quy,
        "cau2_kiem_tra_do_nhay": c2.assign(sample="Top 2"),
        "cau2_tuong_quan_spearman": pd.DataFrame({"task_group": ["All", "NLP"], "spearman": [.2, .4]}),
        "cau3_xep_hang_va_do_ben": c3,
    }
    bo_ve = VeBieuDoTacVu(thu_muc_ra=tmp_path, dpi=50)
    paths = bo_ve.chay(models, c1, c2, c3, cac_bang=cac_bang)
    kiem_tra_png(paths, tmp_path, 20)
    assert {p.name[:2] for p in paths} == {f"{i:02d}" for i in range(1, 21)}
    assert bo_ve.danh_sach_hinh == paths
