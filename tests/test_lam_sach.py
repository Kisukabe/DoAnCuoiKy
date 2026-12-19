"""Kiểm thử mô-đun làm sạch dữ liệu (độc lập với data/ khi chạy pytest)."""

from pathlib import Path

import pandas as pd
import pytest

from src.tac_vu_hf.cau_hinh import doc_cau_hinh
from src.tac_vu_hf.lam_sach import (
    lam_sach,
    thong_ke_lam_sach,
    xuat_ba_bang_sach,
)
from src.tac_vu_hf.lop_co_so import (
    BangRongError,
    CotToanThieuError,
    ThieuCotError,
    thiet_lap_logger,
)
from src.tac_vu_hf.nap import NapDuLieu, nap_du_lieu

MAU_DIR = Path(__file__).resolve().parent / "du_lieu_mau"


def test_lam_sach_du_lieu_mau_khong_sua_goc_va_bat_bien():
    raw = nap_du_lieu(MAU_DIR / "models_mau.jsonl")
    ban_sao = raw.copy(deep=True)

    lan_1 = lam_sach(raw)
    lan_2 = lam_sach(raw)

    pd.testing.assert_frame_equal(raw, ban_sao)
    pd.testing.assert_frame_equal(lan_1, lan_2)
    assert not lan_1.empty
    assert lan_1["id"].is_unique
    assert {"task", "task_group", "year", "quarter", "log_downloads", "arxiv_ids"}.issubset(lan_1.columns)


def test_lam_sach_chay_tu_thu_muc_khac(tmp_path, monkeypatch):
    raw = nap_du_lieu(MAU_DIR / "models_mau.jsonl")
    monkeypatch.chdir(tmp_path)

    ket_qua = lam_sach(raw)
    thong_ke = thong_ke_lam_sach(raw, ket_qua)

    assert not ket_qua.empty
    assert set(thong_ke.keys()) == {
        "gia_tri_thieu",
        "ban_ghi_trung",
        "kieu_sai",
        "danh_muc_chuan_hoa",
    }


def test_lam_sach_bang_rong():
    with pytest.raises(BangRongError):
        lam_sach(pd.DataFrame())


def test_lam_sach_thieu_cot_bat_buoc():
    df = pd.DataFrame({"id": ["org/a"], "createdAt": ["2024-05-01T00:00:00Z"], "likes": [5]})
    with pytest.raises(ThieuCotError):
        lam_sach(df)


def test_lam_sach_cot_toan_gia_tri_thieu():
    df = pd.DataFrame({
        "id": ["org/a", "org/b"],
        "createdAt": ["2024-05-01T00:00:00Z", "2024-06-01T00:00:00Z"],
        "downloads": [None, None],
        "likes": [5, 10],
        "pipeline_tag": ["text-generation", "text-generation"],
        "tags": [["transformers"], ["transformers"]],
    })
    with pytest.raises(CotToanThieuError):
        lam_sach(df)


def test_thong_ke_lam_sach_bat_bien_tinh_tay():
    truoc = pd.DataFrame({
        "id": ["org/m1", "org/m1", "org/m2"],
        "createdAt": [
            "2024-05-01T00:00:00Z",
            "2024-05-01T00:00:00Z",
            "2025-02-01T00:00:00Z",
        ],
        "downloads": [100, 100, 200],
        "downloadsAllTime": [1000, 1000, "khong_phai_so"],
        "likes": [10, 10, 20],
        "pipeline_tag": ["text-generation", "text-generation", None],
        "tags": [["transformers"], ["transformers"], ["diffusers", "text-to-image"]],
    })
    sau = lam_sach(truoc)
    tk = thong_ke_lam_sach(truoc, sau)

    assert tk == {
        "gia_tri_thieu": 1,
        "ban_ghi_trung": 1,
        "kieu_sai": 1,
        "danh_muc_chuan_hoa": 1,
    }


def main():

    # 1. Khởi tạo cấu hình và logger
    cau_hinh = doc_cau_hinh()

    logger = thiet_lap_logger(
        duong_dan=cau_hinh.duong_dan["nhat_ky"]
    )

    # 2. Nạp và concat dữ liệu
    nap = NapDuLieu(
        cau_hinh=cau_hinh,
        logger=logger,
    )

    du_lieu = nap.chay(
        tu_dong_tai=False,
        nap_papers=True,
    )

    # 3. Kiểm tra dữ liệu thô
    print("\n===== DỮ LIỆU THÔ =====")

    for ten, bang in du_lieu.items():
        print(f"{ten}: {bang.shape}")

    # 4. Làm sạch và liên kết dữ liệu
    ket_qua = xuat_ba_bang_sach(
        models_raw=du_lieu["models_raw"],
        papers_raw=du_lieu["papers_raw"],
        cau_hinh=cau_hinh,
        logger=logger,
    )

    models_clean = ket_qua["models_clean"]
    papers_clean = ket_qua["papers_clean"]
    paper_task_clean = ket_qua["paper_task_clean"]

    # 5. Kiểm tra kích thước đầu ra
    print("\n===== DỮ LIỆU SAU LÀM SẠCH =====")

    for ten, bang in ket_qua.items():
        print(f"{ten}: {bang.shape}")

    # 6. Kiểm tra ID trùng lặp
    print("\n===== KIỂM TRA TRÙNG LẶP =====")

    model_trung = models_clean["id"].duplicated().sum()

    paper_trung = papers_clean["work_id"].duplicated().sum()

    paper_task_trung = paper_task_clean.duplicated(
        subset=["work_id", "task"]
    ).sum()

    print("Models trùng ID:", model_trung)
    print("Papers trùng work_id:", paper_trung)
    print("Paper-task trùng:", paper_task_trung)

    assert model_trung == 0, "Models còn ID trùng!"
    assert paper_trung == 0, "Papers còn work_id trùng!"
    assert paper_task_trung == 0, "Paper-task còn trùng!"

    # 7. Kiểm tra nguồn models
    print("\n===== KIỂM TRA NGUỒN MODELS =====")

    first = models_clean["in_first_data"].fillna(False)
    open_data = models_clean["in_open_data"].fillna(False)

    print("Thuộc First Data:", first.sum())
    print("Thuộc Open Data:", open_data.sum())

    print("Chỉ First Data:", (first & ~open_data).sum())
    print("Chỉ Open Data:", (~first & open_data).sum())
    print("Thuộc cả hai:", (first & open_data).sum())
    print("Không thuộc nguồn nào:", (~first & ~open_data).sum())

    assert (first | open_data).all(), (
        "Có model không xác định được nguồn!"
    )

    # 8. Kiểm tra nguồn papers
    print("\n===== KIỂM TRA NGUỒN PAPERS =====")

    oa = papers_clean["in_openalex"].fillna(False)
    hf = papers_clean["in_huggingface"].fillna(False)

    print("Thuộc OpenAlex:", oa.sum())
    print("Thuộc Hugging Face:", hf.sum())

    print("Chỉ OpenAlex:", (oa & ~hf).sum())
    print("Chỉ Hugging Face:", (~oa & hf).sum())
    print("Thuộc cả hai:", (oa & hf).sum())
    print("Không thuộc nguồn nào:", (~oa & ~hf).sum())

    assert (oa | hf).all(), (
        "Có paper không xác định được nguồn!"
    )

    # 9. Kiểm tra phân bố nhóm tác vụ
    print("\n===== PHÂN BỐ NHÓM TÁC VỤ =====")

    print(
        models_clean["task_group"].value_counts(
            dropna=False
        )
    )

    # 10. Kiểm tra chất lượng liên kết paper-task
    print("\n===== KIỂM TRA LIÊN KẾT PAPER-TASK =====")

    tong_papers = papers_clean["work_id"].nunique()

    papers_da_ghep = paper_task_clean["work_id"].nunique()

    papers_chua_ghep = tong_papers - papers_da_ghep

    ty_le_ghep = (
        papers_da_ghep / tong_papers * 100
        if tong_papers else 0
    )

    print("Tổng số papers:", tong_papers)
    print("Số papers ghép được:", papers_da_ghep)
    print("Số papers chưa ghép:", papers_chua_ghep)
    print("Số liên kết paper-task:", len(paper_task_clean))
    print(f"Tỷ lệ ghép thành công: {ty_le_ghep:.2f}%")

    assert paper_task_clean["work_id"].isin(
        papers_clean["work_id"]
    ).all(), "Có liên kết chứa work_id không hợp lệ!"

    assert not models_clean.empty, "Models clean rỗng!"
    assert not papers_clean.empty, "Papers clean rỗng!"

    if paper_task_clean.empty:
        print("CẢNH BÁO: Không có liên kết paper-task!")

    # 11. Kiểm tra mức độ đầy đủ của papers
    print("\n===== CHẤT LƯỢNG DỮ LIỆU PAPERS =====")

    cac_cot = [
        "arxiv_id",
        "doi",
        "cited_by_count",
        "hf_upvotes",
        "hf_num_comments",
        "hf_github_stars",
    ]

    for cot in cac_cot:
        so_hop_le = papers_clean[cot].notna().sum()
        ty_le = so_hop_le / len(papers_clean) * 100

        print(
            f"{cot}: {so_hop_le:,}/{len(papers_clean):,}"
            f" ({ty_le:.2f}%)"
        )

    print("\nHoàn thành kiểm thử nạp và làm sạch dữ liệu!")


if __name__ == "__main__":
    main()