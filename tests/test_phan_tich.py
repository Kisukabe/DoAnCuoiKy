"""Kiểm thử tích hợp EDA từ đúng ba CSV sạch, không ghi đè kết quả."""
from pathlib import Path
import pandas as pd
import pytest
from src.tac_vu_hf.cau_hinh import doc_cau_hinh
from src.tac_vu_hf.phan_tich import PhanTichTacVu

@pytest.fixture(scope="module")
def du_lieu():
    goc = Path(__file__).resolve().parent.parent
    ch = doc_cau_hinh(goc / "cau_hinh.yaml")
    p = ch.duong_dan["processed"]
    models = pd.read_csv(p / "models_papers_linkage.csv", dtype={"id": "string", "in_likes_sample": "boolean", "in_downloads_sample": "boolean"})
    papers = pd.read_csv(p / "papers_clean.csv", dtype={"work_id": "string"})
    links = pd.read_csv(p / "paper_task_clean.csv", dtype={"work_id": "string"})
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

    assert not l.duplicated(
        ["work_id", "task"]
    ).any()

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
    assert j.n_union == 2*n-j.n_overlap
    assert j.jaccard == pytest.approx(j.n_overlap/j.n_union)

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

def test_cau4_lien_ket_nghien_cuu(ket_qua):
    bang = ket_qua["cau4_thong_ke_lien_ket_nghien_cuu"]
    assert bang["research_status"].tolist() == ["linked", "unlinked"]
    assert bang["n_models"].sum() == 55736
    assert bang["ti_trong_pct"].sum() == pytest.approx(100)
    assert "downloads_per_month_mean" in bang.columns
    assert "age_months_mean" in bang.columns
    assert len(bang.columns) == 22
