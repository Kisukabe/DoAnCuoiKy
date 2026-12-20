"""Mô-đun lớp cơ sở, ngoại lệ riêng và logging."""

from __future__ import annotations

import logging

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any


# ==================================================
# 1. HỆ THỐNG NGOẠI LỆ RIÊNG
# ==================================================

class LoiDuLieuError(Exception):
    """Lớp ngoại lệ cơ sở cho các lỗi dữ liệu."""


class BangRongError(LoiDuLieuError):
    """Phát sinh khi bảng dữ liệu không có dòng."""


class ThieuCotError(LoiDuLieuError):
    """Phát sinh khi thiếu cột dữ liệu bắt buộc."""


class CotToanThieuError(LoiDuLieuError):
    """Phát sinh khi một cột bắt buộc toàn giá trị thiếu."""


class DuLieuKhongHopLeError(LoiDuLieuError):
    """Phát sinh khi dữ liệu sai kiểu hoặc không hợp lệ."""


# ==================================================
# 2. THIẾT LẬP LOGGER
# ==================================================

def thiet_lap_logger(
    ten: str = "tac_vu_hf",
    duong_dan: str | Path | None = None,
    muc: int = logging.INFO
) -> logging.Logger:
    """
    Thiết lập logger dùng chung cho chương trình.

    Tham so:
        ten: Tên của logger.
        duong_dan: Đường dẫn đến tệp nhật ký.
        muc: Mức độ ghi nhật ký.

    Tra ve:
        Đối tượng logging.Logger đã được cấu hình.
    """

    logger = logging.getLogger(ten)

    # Thiết lập mức ghi nhật ký.
    logger.setLevel(muc)

    # Tránh truyền log lên root logger gây lặp nội dung.
    logger.propagate = False

    # Định dạng nội dung nhật ký.
    formatter = logging.Formatter(
        fmt=(
            "%(asctime)s | %(levelname)s | "
            "%(name)s | %(message)s"
        ),
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Chỉ ghi ra file khi có đường dẫn được cung cấp.
    if duong_dan is not None:

        path = Path(duong_dan).resolve()

        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # Kiểm tra để tránh tạo FileHandler trùng.
        da_co_handler = any(
            isinstance(handler, logging.FileHandler)
            and Path(handler.baseFilename) == path
            for handler in logger.handlers
        )

        if not da_co_handler:

            file_handler = logging.FileHandler(
                path,
                mode="a",
                encoding="utf-8"
            )

            file_handler.setFormatter(formatter)

            logger.addHandler(file_handler)

    # Không in log ngoài ý muốn nếu chưa cấu hình file.
    if not logger.handlers:
        logger.addHandler(logging.NullHandler())

    return logger

# ==================================================
# 3. LỚP TRỪU TƯỢNG CƠ SỞ
# ==================================================

class LopCoSo(ABC):
    """
    Lớp trừu tượng cơ sở dùng chung cho các mô-đun.

    Cung cấp:
        - Quản lý cấu hình.
        - Quản lý logger.
        - Theo dõi các bước xử lý.
        - Giao diện thực thi thống nhất.
    """

    def __init__(
        self,
        cau_hinh: Any,
        logger: logging.Logger | None = None
    ) -> None:
        """
        Khởi tạo đối tượng lớp cơ sở.

        Tham so:
            cau_hinh: Đối tượng chứa cấu hình dự án.
            logger: Đối tượng ghi nhật ký.
        """

        self.cau_hinh = cau_hinh

        self.logger = (
            logger
            if logger is not None
            else thiet_lap_logger(
                duong_dan=(
                    cau_hinh.duong_dan.get["nhat_ky"]
                    if cau_hinh is not None
                    else None
                )
            )
        )

        # Lưu lịch sử các bước xử lý.
        self._cac_buoc: list[str] = []

    @property
    def so_buoc(self) -> int:
        """
        Tra ve:
            Số bước xử lý đã được ghi nhận.
        """

        return len(self._cac_buoc)

    @property
    def cac_buoc(self) -> tuple[str, ...]:
        """
        Tra ve:
            Lịch sử các bước xử lý dưới dạng tuple.
        """

        return tuple(self._cac_buoc)

    def __len__(self) -> int:
        """
        Tra ve:
            Số bước xử lý đã được ghi nhận.
        """

        return self.so_buoc

    def __repr__(self) -> str:
        """
        Tra ve:
            Chuỗi biểu diễn thông tin của đối tượng.
        """

        return (
            f"{self.__class__.__name__}("
            f"so_buoc={self.so_buoc})"
        )

    def ghi_buoc(
        self,
        ten_buoc: str,
        chi_tiet: str = "",
        muc: int = logging.INFO
    ) -> None:
        """
        Ghi nhận một bước xử lý vào lịch sử và logger.

        Tham so:
            ten_buoc: Tên bước xử lý.
            chi_tiet: Thông tin bổ sung.
            muc: Mức độ ghi nhật ký.
        """

        noi_dung = (
            f"[{self.__class__.__name__}] "
            f"{ten_buoc}"
        )

        if chi_tiet:
            noi_dung += f" | {chi_tiet}"

        self._cac_buoc.append(noi_dung)

        self.logger.log(muc, noi_dung)

    @abstractmethod
    def chay(
        self,
        *args: Any,
        **kwargs: Any
    ) -> Any:
        """
        Thực thi bước xử lý chính.

        Phương thức này bắt buộc phải được cài đặt
        bởi các lớp con.
        """

        raise NotImplementedError

