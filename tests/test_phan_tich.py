"""Kiểm thử mô-đun phân tích EDA độc lập, không cần mạng hoặc dữ liệu trong data/."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.tac_vu_hf.cau_hinh import CauHinh
from src.tac_vu_hf.lop_co_so import BangRongError, ThieuCotError
from src.tac_vu_hf.phan_tich import PhanTichTacVu, tong_hop, tra_loi_cau_hoi


@pytest.fixture(scope="module")
def du_lieu(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("eda_test")
    ch = CauHinh(
        thu_muc_goc=tmp,
        duong_dan={
            "bang": tmp / "bang",
            "hinh": tmp / "hinh",
            "nhat_ky": tmp / "nhat_ky.log",
        },
        nguon={},
        tham_so={
            "ngay_bat_dau": "2022-01-01",
            "ngay_khoa_so": "2026-10-31",
            "top_n_nhom": 4,
            "top_n_nhay": 2,
            "so_model_toi_thieu": 2,
            "nguong_nhan_hiem": 0.005,
            "top_task": 5,
            "top_task_bieu_do": 5,
            "dpi": 150,
            "ty_le_loai_outlier": 0.01,
        },
    )

    rows = []
    tasks = [
        ("text-generation", "NLP"),
        ("text-to-image", "Generative Visual"),
        ("image-text-to-text", "Multimodal"),
    ]
    idx = 0
    for year in (2022, 2023, 2024, 2025, 2026):
        for task, group in tasks:
            idx += 1
            dl = 100 * idx
            dl_all = 1000 * idx
            likes = 10 * idx
            age = float(max(2, (2026 - year) * 12 + 3))
            rows.append({
                "id": f"org/model-{idx}",
                "year": year,
                "quarter": f"{year}Q2",
                "task": task,
                "task_group": group,
                "downloads": dl,
                "downloads_all": dl_all,
                "likes": likes,
                "log_downloads": float(np.log1p(dl)),
                "age_months": age,
                "downloads_per_month": dl_all / age,
                "in_likes_sample": idx % 2 == 0 or idx <= 6,
                "in_downloads_sample": idx % 2 == 1 or idx <= 6,
                "research_status": "linked" if idx % 3 == 0 else "unlinked",
            })
    models = pd.DataFrame(rows)
    models["id"] = models["id"].astype("string")
    models["in_likes_sample"] = models["in_likes_sample"].astype("boolean")
    models["in_downloads_sample"] = models["in_downloads_sample"].astype("boolean")

    papers = pd.DataFrame({
        "work_id": pd.Series(["arxiv:2401.00001", "arxiv:2501.00002"], dtype="string"),
        "cited_by_count": [50, 120],
    })
    links = pd.DataFrame({
        "work_id": pd.Series(["arxiv:2401.00001", "arxiv:2501.00002"], dtype="string"),
        "task": ["text-generation", "text-to-image"],
        "task_group": ["NLP", "Generative Visual"],
    })
    return ch, models, papers, links


@pytest.fixture(scope="module")
def ket_qua(du_lieu):
    ch, models, papers, links = du_lieu
    return PhanTichTacVu(ch).chay(models, links, papers, luu_ket_qua=False)


def test_du_lieu_dau_vao(du_lieu):
    _, m, p, l = du_lieu
    assert not m.empty and not p.empty and not l.empty
    assert m["id"].notna().all()
    assert m["id"].is_unique
    assert p["work_id"].notna().all()
    assert p["work_id"].is_unique
    assert l["work_id"].notna().all()
    assert not l.duplicated(["work_id", "task"]).any()
    assert l["work_id"].isin(p["work_id"]).all()


def test_cau1(ket_qua, du_lieu):
    _, m, _, _ = du_lieu
    b = ket_qua["cau1_ty_trong_task_group_theo_nam"]
    assert b.so_luong.sum() == len(m)
    assert b.groupby("year").ty_trong_pct.sum().sub(100).abs().lt(1e-8).all()


def test_cau2(ket_qua, du_lieu):
    ch, *_ = du_lieu
    n = ch.tham_so["top_n_nhom"]
    b = ket_qua["cau2_so_sanh_task_group"]
    assert b.downloads_count.sum() == b.likes_count.sum() == n
    assert b.downloads_share_pct.sum() == pytest.approx(100)
    assert b.likes_share_pct.sum() == pytest.approx(100)
    j = ket_qua["cau2_chong_lan_jaccard"].iloc[0]
    assert j.n_union == 2 * n - j.n_overlap
    assert j.jaccard == pytest.approx(j.n_overlap / j.n_union)


def test_cau3(ket_qua, du_lieu):
    ch, _, _, links = du_lieu
    b = ket_qua["cau3_proxy_toc_do_tang"].set_index("task")
    expected = links.groupby("task")["work_id"].nunique().reindex(b.index, fill_value=0)
    assert b.so_bai_bao.eq(expected).all()
    assert b.n_co_trich_dan.le(b.so_bai_bao).all()
    r = ket_qua["cau3_xep_hang_va_do_ben"]
    assert not r.empty
    assert r.n.ge(ch.tham_so["so_model_toi_thieu"]).all()
    assert r.B2_n.ge(ch.tham_so["so_model_toi_thieu"]).all()
    assert r.task.ne("no_pipeline_tag").all()


def test_bang_dau_ra(ket_qua):
    assert len(ket_qua) == 17
    assert all(isinstance(b, pd.DataFrame) for b in ket_qua.values())


@pytest.mark.parametrize("alpha,expected", [
    (None, 0.05),
    (0.10, 0.10),
    (0, 0.05),
    (1, 0.05),
    (-0.1, 0.05),
    (float("nan"), 0.05),
])
def test_chuan_hoa_alpha_mann_whitney(alpha, expected):
    assert PhanTichTacVu.chuan_hoa_alpha_mann_whitney(alpha) == expected


def test_kiem_dinh_mann_whitney_linked_unlinked():
    models = pd.DataFrame({
        "research_status": ["linked", "linked", "unlinked", "unlinked"],
        "downloads": [10, 20, 30, 40],
        "likes": [1, 2, 3, 4],
        "downloads_per_month": [5, 10, 15, 20],
    })
    bang = PhanTichTacVu.kiem_dinh_lien_ket_nghien_cuu(models, alpha=0.10)

    assert bang["metric"].tolist() == ["downloads", "likes", "downloads_per_month"]
    assert bang["n_linked"].tolist() == [2, 2, 2]
    assert bang["n_unlinked"].tolist() == [2, 2, 2]
    assert bang["alpha"].eq(0.10).all()
    assert bang["hypothesis"].eq("F_L = F_U").all()
    assert bang["p_value"].notna().all()


def test_cau4_lien_ket_nghien_cuu(ket_qua, du_lieu):
    _, m, _, _ = du_lieu
    bang = ket_qua["cau4_thong_ke_lien_ket_nghien_cuu"]
    assert bang["research_status"].tolist() == ["linked", "unlinked"]
    assert bang["n_models"].sum() == len(m)
    assert bang["ti_trong_pct"].sum() == pytest.approx(100)
    assert "downloads_per_month_mean" in bang.columns
    assert "age_months_mean" in bang.columns
    assert len(bang.columns) == 22


def test_tong_hop_hop_le(du_lieu):
    _, m, _, _ = du_lieu
    kq = tong_hop(m, ["task_group"])
    assert not kq.empty
    assert kq["so_model"].sum() == len(m)
    assert {"task_group", "so_model", "tong_downloads", "trung_vi_downloads"}.issubset(kq.columns)


def test_tong_hop_thieu_cot(du_lieu):
    _, m, _, _ = du_lieu
    with pytest.raises(ThieuCotError):
        tong_hop(m, ["cot_khong_ton_tai"])


def test_tong_hop_bang_rong():
    with pytest.raises(BangRongError):
        tong_hop(pd.DataFrame(), ["task_group"])


def test_tra_loi_cau_hoi_hop_le(du_lieu):
    _, m, _, _ = du_lieu
    kq = tra_loi_cau_hoi(m)
    assert {"cau1", "cau2", "cau3"}.issubset(kq.keys())
    assert kq["cau1"]["so_model"] == len(m)


def test_tra_loi_cau_hoi_bang_rong():
    with pytest.raises(BangRongError):
        tra_loi_cau_hoi(pd.DataFrame())


def test_tra_loi_cau_hoi_thieu_cot(du_lieu):
    _, m, _, _ = du_lieu
    with pytest.raises(ThieuCotError):
        tra_loi_cau_hoi(m.drop(columns=["downloads"]))
