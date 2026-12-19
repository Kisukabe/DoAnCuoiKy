"""Đọc và kiểm tra cấu hình tập trung từ cau_hinh.yaml."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any
from datetime import date

import yaml


@dataclass(frozen=True)
class CauHinh:
    """Đối tượng chứa toàn bộ đường dẫn, nguồn dữ liệu và tham số chạy."""

    thu_muc_goc: Path
    duong_dan: dict[str, Path]
    nguon: dict[str, Any]
    tham_so: dict[str, Any]

    def duong_dan_raw_model(self, khoa: str) -> Path:
        ten_file = self.nguon["file_models"][khoa]
        return self.duong_dan["raw"] / ten_file

    def duong_dan_raw_papers(self, khoa: str = "openalex") -> Path:
        file_papers = self.nguon.get("file_papers")
        if isinstance(file_papers, dict):
            ten_file = file_papers[khoa]
        elif isinstance(file_papers, str):
            ten_file = file_papers
        else:
            ten_file = self.nguon["openalex_papers"]
        return self.duong_dan["raw"] / ten_file


def doc_cau_hinh(duong_dan_yaml: str | Path = "cau_hinh.yaml") -> CauHinh:
    """Đọc file YAML cấu hình, kiểm tra khóa bắt buộc và chuẩn hóa đường dẫn."""
    yaml_path = Path(duong_dan_yaml).resolve()
    if not yaml_path.exists():
        raise FileNotFoundError(f"Không tìm thấy tệp cấu hình: {yaml_path}")

    with yaml_path.open("r", encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}

    for muc in ("duong_dan", "nguon", "tham_so"):
        if muc not in raw or not isinstance(raw[muc], dict):
            raise ValueError(f"Tệp cấu hình thiếu mục bắt buộc '{muc}'.")

    thu_muc_goc = yaml_path.parent
    duong_dan: dict[str, Path] = {}
    for k, v in raw["duong_dan"].items():
        p = Path(v)
        duong_dan[k] = p if p.is_absolute() else (thu_muc_goc / p)

    # Đảm bảo các thư mục làm việc tồn tại
    for khoa_thu_muc in ("raw", "external", "interim", "processed", "hinh", "bang"):
        if khoa_thu_muc in duong_dan:
            duong_dan[khoa_thu_muc].mkdir(parents=True, exist_ok=True)

    # Kiểm tra tham số thời gian cơ bản
    try:
        ngay_bd = date.fromisoformat(
        str(raw["tham_so"]["ngay_bat_dau"])
        )

        ngay_ks = date.fromisoformat(
        str(raw["tham_so"]["ngay_khoa_so"])
        )

    except (KeyError, ValueError, TypeError) as e:
        raise ValueError(
            "Cấu hình ngày không hợp lệ."
        ) from e

    if ngay_bd > ngay_ks:
        raise ValueError(
        "Ngày bắt đầu phải nhỏ hơn hoặc bằng ngày khóa sổ."
    )

    return CauHinh(
        thu_muc_goc=thu_muc_goc,
        duong_dan=duong_dan,
        nguon=raw["nguon"],
        tham_so=raw["tham_so"],
    )
