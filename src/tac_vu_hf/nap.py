"""Nạp dữ liệu thô từ đĩa hoặc tải từ Hugging Face Hub khi chưa có sẵn."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from .lop_co_so import (
    LopCoSo,
    BangRongError,
    DuLieuKhongHopLeError,
)


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nạp dữ liệu thô từ tệp JSONL.

    Tham số
    -------
    duong_dan : str | Path
        Đường dẫn đến tệp dữ liệu thô.

    Trả về
    -------
    pd.DataFrame
        Bảng dữ liệu đã được nạp.

    Ngoại lệ
    --------
    FileNotFoundError
        Khi tệp không tồn tại.
    BangRongError
        Khi tệp không chứa dữ liệu.
    DuLieuKhongHopLeError
        Khi dữ liệu JSON không hợp lệ.
    """
    return NapDuLieu(cau_hinh=None).doc_jsonl(
        Path(duong_dan)
    )


class NapDuLieu(LopCoSo):
    """Nạp và nối dữ liệu thô từ các nguồn models và papers."""

    def dam_bao_tep(
        self,
        duong_dan: Path,
        repo_id: str,
        ten_tep: str,
        tu_dong_tai: bool = False,
    ) -> Path:
        """Kiểm tra tệp đã có hoặc tải từ Hugging Face Hub."""

        if duong_dan.is_file():
            if duong_dan.stat().st_size > 0:
                return duong_dan

        if not tu_dong_tai:
            if duong_dan.is_file():
                raise BangRongError(
                    f"Tệp dữ liệu bị rỗng: {duong_dan}"
                )

            raise FileNotFoundError(
                f"Không tìm thấy tệp dữ liệu thô: {duong_dan}. "
                f"Hãy đặt tệp vào data/raw/ hoặc bật "
                f"tu_dong_tai=True để tải từ {repo_id}."
            )

        from huggingface_hub import hf_hub_download

        duong_dan.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.ghi_buoc(
            ten_buoc=f"Đang tải {ten_tep}",
            chi_tiet=f"{repo_id} -> {duong_dan.parent}",
        )

        tep_da_tai = Path(
            hf_hub_download(
                repo_id=repo_id,
                filename=ten_tep,
                repo_type="dataset",
                local_dir=str(duong_dan.parent),
                force_download=(
                    duong_dan.is_file()
                    and duong_dan.stat().st_size == 0
                ),
            )
        )

        if not tep_da_tai.is_file():
            raise FileNotFoundError(
                f"Không tìm thấy tệp sau khi tải: {tep_da_tai}"
            )

        if tep_da_tai.stat().st_size == 0:
            raise BangRongError(
                f"Tệp tải về không chứa dữ liệu: {tep_da_tai}"
            )

        return tep_da_tai

    def doc_jsonl(
        self,
        duong_dan: Path,
    ) -> pd.DataFrame:
        """Đọc JSONL và kiểm tra tính hợp lệ của từng bản ghi."""

        records: list[dict[str, Any]] = []

        with duong_dan.open("r", encoding="utf-8") as f:

            for so_dong, dong in enumerate(f, start=1):

                dong = dong.strip()

                if not dong:
                    continue

                try:
                    ban_ghi = json.loads(dong)

                except json.JSONDecodeError as e:
                    raise DuLieuKhongHopLeError(
                        f"JSON không hợp lệ tại dòng {so_dong} "
                        f"trong tệp {duong_dan.name}."
                    ) from e

                if not isinstance(ban_ghi, dict):
                    raise DuLieuKhongHopLeError(
                        f"Bản ghi tại dòng {so_dong} "
                        f"trong tệp {duong_dan.name} "
                        f"không phải JSON object."
                    )

                records.append(ban_ghi)

        if not records:
            raise BangRongError(
                f"Tệp không chứa bản ghi: {duong_dan}"
            )

        df = pd.DataFrame(records)

        if df.empty:
            raise BangRongError(
                f"DataFrame không chứa dữ liệu: {duong_dan}"
            )

        self.ghi_buoc(
            ten_buoc=f"Nạp {duong_dan.name}",
            chi_tiet=f"{len(df)} dòng × {len(df.columns)} cột",
        )

        return df

    def nap_df(
        self,
        ten_tep: str,
        repo_id: str,
        tu_dong_tai: bool = False,
    ) -> pd.DataFrame:
        """Nạp một tệp JSONL từ đĩa hoặc Hugging Face Hub."""
        duong_dan = self.cau_hinh.duong_dan["raw"] / ten_tep
        duong_dan = self.dam_bao_tep(
            duong_dan=duong_dan,
            repo_id=repo_id,
            ten_tep=ten_tep,
            tu_dong_tai=tu_dong_tai,
        )
        return self.doc_jsonl(duong_dan)

    def concat_df(
        self,
        cac_df: dict[str, pd.DataFrame],
    ) -> pd.DataFrame:
        """Nối các bảng theo chiều dọc và gắn nhãn nguồn thu thập."""
        if not cac_df:
            raise BangRongError("Không có bảng dữ liệu để nối.")

        df = pd.concat(
            [data.assign(source=ten) for ten, data in cac_df.items()],
            ignore_index=True,
            sort=False,
        )
        self.ghi_buoc(
            ten_buoc="Concat dữ liệu",
            chi_tiet=" | ".join(
                f"{ten}: {len(data):,} dòng"
                for ten, data in cac_df.items()
            ) + f" | Tổng: {len(df):,} dòng",
        )
        return df

    def chay(
        self,
        tu_dong_tai: bool = False,
        nap_papers: bool = True,
    ) -> dict[str, pd.DataFrame]:
        """Nạp và nối models; nạp riêng hai nguồn papers."""
        self.ghi_buoc("Bắt đầu nạp dữ liệu thô.")
        nguon = self.cau_hinh.nguon

        models_raw = self.concat_df({
            "first_data": self.nap_df(
                nguon["file_models"]["likes"],
                nguon["repo_models"],
                tu_dong_tai=tu_dong_tai,
            ),
            "open_data": self.nap_df(
                nguon["file_models"]["downloads"],
                nguon["repo_models"],
                tu_dong_tai=tu_dong_tai,
            ),
        })

        # Giữ cờ nguồn cũ để tương thích với lam_sach.py và phan_tich.py.
        models_raw["in_likes_sample"] = models_raw["source"].eq("first_data")
        models_raw["in_downloads_sample"] = models_raw["source"].eq("open_data")

        ket_qua = {"models_raw": models_raw}
        
        if nap_papers:
            file_papers = nguon["file_papers"]
            ket_qua["papers_raw"] = self.concat_df({
                "openalex": self.nap_df(
                    ten_tep=file_papers["openalex"],
                    repo_id=nguon["repo_papers"],
                    tu_dong_tai=tu_dong_tai,
                ),
                "huggingface": self.nap_df(
                    ten_tep=file_papers["huggingface"],
                    repo_id=nguon["repo_papers"],
                    tu_dong_tai=tu_dong_tai,
                ),
            })
        self.ghi_buoc(
            ten_buoc="Hoàn tất nạp dữ liệu",
            chi_tiet=", ".join(ket_qua.keys()),
        )
        return ket_qua
