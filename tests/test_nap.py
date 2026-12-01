"""Kiểm thử mô-đun cấu hình và nạp dữ liệu (cau_hinh.py, nap.py)."""

from pathlib import Path

from tac_vu_hf.cau_hinh import doc_cau_hinh
from tac_vu_hf.nap import NapDuLieu


def test_doc_cau_hinh():
    ch = doc_cau_hinh(Path(__file__).resolve().parent.parent / "cau_hinh.yaml")
    assert ch.tham_so["ngay_bat_dau"] == "2022-01-01"
    assert ch.tham_so["ngay_khoa_so"] == "2026-10-31"
    assert ch.nguon["repo_models"] == "Kisukabe/hf-models-raw-2022-2026"


def test_nap_doc_jsonl_mau():
    goc = Path(__file__).resolve().parent.parent
    ch = doc_cau_hinh(goc / "cau_hinh.yaml")
    nap = NapDuLieu(ch)
    df_models = nap.doc_jsonl(goc / "tests" / "du_lieu_mau" / "models_mau.jsonl")
    df_papers = nap.doc_jsonl(goc / "tests" / "du_lieu_mau" / "papers_mau.jsonl")
    assert len(df_models) == 10
    assert len(df_papers) == 3
    assert "pipeline_tag" in df_models.columns
    assert "primary_topic" in df_papers.columns
