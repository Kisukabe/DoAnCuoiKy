"""Kiểm thử mô-đun nạp dữ liệu, cấu hình và lớp cơ sở (không cần mạng hoặc data/)."""
from __future__ import annotations

from pathlib import Path

import pytest

from src.tac_vu_hf.bieu_do import VeBieuDoTacVu
from src.tac_vu_hf.cau_hinh import doc_cau_hinh
from src.tac_vu_hf.lop_co_so import BangRongError, DuLieuKhongHopLeError
from src.tac_vu_hf.nap import NapDuLieu, nap_du_lieu

ROOT_DIR = Path(__file__).resolve().parent.parent
MAU_DIR = Path(__file__).resolve().parent / "du_lieu_mau"


def test_nap_du_lieu_hop_le():
    df_models = nap_du_lieu(MAU_DIR / "models_mau.jsonl")
    df_papers = nap_du_lieu(MAU_DIR / "papers_mau.jsonl")

    assert not df_models.empty
    assert not df_papers.empty
    assert "id" in df_models.columns
    assert "doi" in df_papers.columns


def test_nap_du_lieu_tep_khong_ton_tai(tmp_path):
    with pytest.raises(FileNotFoundError):
        nap_du_lieu(tmp_path / "khong_ton_tai.jsonl")


def test_nap_du_lieu_tep_rong(tmp_path):
    tep_rong = tmp_path / "rong.jsonl"
    tep_rong.write_text("", encoding="utf-8")

    with pytest.raises(BangRongError):
        nap_du_lieu(tep_rong)


def test_nap_du_lieu_json_khong_hop_le(tmp_path):
    tep_loi = tmp_path / "loi.jsonl"
    tep_loi.write_text("{json hong\n", encoding="utf-8")

    with pytest.raises(DuLieuKhongHopLeError):
        nap_du_lieu(tep_loi)


def test_lop_co_so_khoi_tao_khong_truyen_logger(tmp_path):
    ch = doc_cau_hinh(ROOT_DIR / "cau_hinh.yaml")
    nap = NapDuLieu(cau_hinh=ch)
    bo_ve = VeBieuDoTacVu(cau_hinh=ch, thu_muc_ra=tmp_path, dpi=50)

    assert nap.logger is not None
    assert bo_ve.logger is not None
    assert len(nap) == 0


def test_cau_hinh_duong_dan_raw_papers():
    ch = doc_cau_hinh(ROOT_DIR / "cau_hinh.yaml")
    oa_path = ch.duong_dan_raw_papers("openalex")
    hf_path = ch.duong_dan_raw_papers("huggingface")

    assert oa_path.name == ch.nguon["file_papers"]["openalex"]
    assert hf_path.name == ch.nguon["file_papers"]["huggingface"]
    assert oa_path.parent == ch.duong_dan["raw"]
    assert hf_path.parent == ch.duong_dan["raw"]
    assert ch.duong_dan_raw_model("likes").name == "hf_models_likes_raw.jsonl"
    assert ch.duong_dan_raw_model("downloads").name == "hf_models_downloads_raw.jsonl"


def test_giao_dien_cong_khai_dung_6_ham():
    import src.tac_vu_hf as goi

    assert goi.__all__ == [
        "nap_du_lieu",
        "lam_sach",
        "thong_ke_lam_sach",
        "tong_hop",
        "tra_loi_cau_hoi",
        "ve_bieu_do",
    ]


def test_chay_thieu_cau_hinh_thoat_ma_loi_gon(monkeypatch, capsys):
    import sys
    import chay

    monkeypatch.setattr(sys, "argv", ["chay.py", "--cau-hinh", "khong_ton_tai.yaml"])
    with pytest.raises(SystemExit) as exc:
        chay.main()

    assert exc.value.code == 1
    captured = capsys.readouterr()
    assert "khong_ton_tai.yaml" in captured.err
    assert "Traceback" not in captured.err
