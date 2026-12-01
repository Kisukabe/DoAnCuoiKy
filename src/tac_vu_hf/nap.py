"""Nạp dữ liệu thô từ đĩa hoặc tải từ Hugging Face Hub khi chưa có sẵn."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from .lop_co_so import LopCoSo


class NapDuLieu(LopCoSo):
    """Lớp nạp dữ liệu thô (Dataset 1 models & Dataset 2 OpenAlex papers)."""

    def dam_bao_tep(self, duong_dan: Path, repo_id: str, ten_tep: str, tu_dong_tai: bool = False) -> Path:
        """Kiểm tra tệp đã có trong data/raw; tùy chọn tải từ HF Hub nếu thiếu."""
        if duong_dan.exists():
            return duong_dan
        if not tu_dong_tai:
            raise FileNotFoundError(
                f"Không tìm thấy tệp dữ liệu thô: {duong_dan}. "
                f"Hãy đặt tệp vào data/raw/ hoặc bật tu_dong_tai=True để tải từ {repo_id}."
            )
        from huggingface_hub import hf_hub_download

        self.logger.info("Đang tải %s từ repo %s về %s...", ten_tep, repo_id, duong_dan.parent)
        hf_hub_download(
            repo_id=repo_id,
            filename=ten_tep,
            repo_type="dataset",
            local_dir=str(duong_dan.parent),
        )
        return duong_dan

    def doc_jsonl(self, duong_dan: Path) -> pd.DataFrame:
        """Đọc tệp JSONL an toàn bằng json thuần (tránh lỗi ép kiểu lồng của datasets)."""
        records: list[dict[str, Any]] = []
        with duong_dan.open("r", encoding="utf-8") as f:
            for dong in f:
                dong = dong.strip()
                if dong:
                    records.append(json.loads(dong))
        df = pd.DataFrame(records)
        self.logger.info("Đã nạp %s: %d dòng × %d cột.", duong_dan.name, len(df), len(df.columns))
        return df

    def nap_models(self, khoa: str = "merged", tu_dong_tai: bool = False) -> pd.DataFrame:
        """Nạp một subset của Dataset 1 ('likes', 'downloads', hoặc 'merged')."""
        ten_tep = self.cau_hinh.nguon["file_models"][khoa]
        duong_dan = self.cau_hinh.duong_dan["raw"] / ten_tep
        duong_dan = self.dam_bao_tep(
            duong_dan=duong_dan,
            repo_id=self.cau_hinh.nguon["repo_models"],
            ten_tep=ten_tep,
            tu_dong_tai=tu_dong_tai,
        )
        return self.doc_jsonl(duong_dan)

    def nap_papers(self, tu_dong_tai: bool = False) -> pd.DataFrame:
        """Nạp Dataset 2 (OpenAlex papers) — đọc trực tiếp JSONL, không dùng datasets.load_dataset."""
        ten_tep = self.cau_hinh.nguon["file_papers"]
        duong_dan = self.cau_hinh.duong_dan["raw"] / ten_tep
        duong_dan = self.dam_bao_tep(
            duong_dan=duong_dan,
            repo_id=self.cau_hinh.nguon["repo_papers"],
            ten_tep=ten_tep,
            tu_dong_tai=tu_dong_tai,
        )
        return self.doc_jsonl(duong_dan)

    def chay(self, tu_dong_tai: bool = False, nap_papers: bool = True) -> dict[str, pd.DataFrame]:
        """Nạp bảng chính `merged` (và tùy chọn `papers`)."""
        ket_qua: dict[str, pd.DataFrame] = {
            "merged": self.nap_models("merged", tu_dong_tai=tu_dong_tai),
        }
        if nap_papers:
            duong_dan_p = self.cau_hinh.duong_dan_raw_papers()
            if duong_dan_p.exists() or tu_dong_tai:
                ket_qua["papers"] = self.nap_papers(tu_dong_tai=tu_dong_tai)
        return ket_qua
