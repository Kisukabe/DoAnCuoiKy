
"""Mô-đun trực quan hóa kết quả phân tích tác vụ AI trên Hugging Face."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from .lop_co_so import (
    LopCoSo,
    BangRongError,
    ThieuCotError,
)


class VeBieuDoTacVu(LopCoSo):
    """Trực quan hóa dữ liệu và lưu biểu đồ dưới dạng PNG."""

    def __init__(
        self,
        cau_hinh: Any = None,
        logger: Any = None,
        thu_muc_ra: str | Path | None = None,
        dpi: int = 150,
    ) -> None:

        super().__init__(
            cau_hinh=cau_hinh,
            logger=logger,
        )

        if thu_muc_ra is None:
            if cau_hinh is not None:
                thu_muc_ra = cau_hinh.duong_dan["hinh"]
            else:
                thu_muc_ra = Path("ket_qua/hinh")

        self.thu_muc_ra = Path(thu_muc_ra)
        self.thu_muc_ra.mkdir(parents=True, exist_ok=True)

        self.dpi = dpi
        self._danh_sach_hinh: list[Path] = []

        sns.set_theme(style="whitegrid")

    @property
    def danh_sach_hinh(self) -> list[Path]:
        """Trả về danh sách biểu đồ đã xuất."""
        return self._danh_sach_hinh.copy()

    # ==================================================
    # A. PHƯƠNG THỨC HỖ TRỢ
    # ==================================================

    def kiem_tra_bang(
        self,
        df: pd.DataFrame,
        cac_cot: list[str],
    ) -> None:
        """Kiểm tra DataFrame và các cột cần thiết."""

        if df.empty:
            raise BangRongError(
                "Không thể vẽ biểu đồ từ bảng rỗng."
            )

        cot_thieu = [
            cot for cot in cac_cot
            if cot not in df.columns
        ]

        if cot_thieu:
            raise ThieuCotError(
                f"Thiếu các cột để vẽ biểu đồ: {cot_thieu}"
            )

    def luu_hinh(
        self,
        fig: plt.Figure,
        ten_tep: str,
    ) -> Path:
        """Lưu biểu đồ và ghi nhận lịch sử thực thi."""

        duong_dan = self.thu_muc_ra / ten_tep

        try:
            fig.tight_layout()

            fig.savefig(
                duong_dan,
                dpi=self.dpi,
                bbox_inches="tight",
                facecolor="white",
            )
        finally:
            plt.close(fig)

        self._danh_sach_hinh.append(duong_dan)

        self.ghi_buoc(
            ten_buoc="Xuất biểu đồ",
            chi_tiet=str(duong_dan),
        )

        return duong_dan

    # ==================================================
    # B. BIỂU ĐỒ TỔNG QUAN
    # ==================================================

    def ve_tong_quan(
        self,
        df: pd.DataFrame,
    ) -> None:
        """Vẽ các biểu đồ mô tả tập dữ liệu models."""

        self.kiem_tra_bang(
            df,
            ["year", "task_group", "downloads", "likes"],
        )

        # Hình 01: Số lượng model theo năm

        bang_nam = (
            df.groupby("year")
            .size()
            .sort_index()
        )

        fig, ax = plt.subplots(figsize=(10, 6))

        bang_nam.plot.bar(
            ax=ax,
            color="#3975B7",
        )

        ax.set_title("Số lượng mô hình theo năm")
        ax.set_xlabel("Năm tạo mô hình")
        ax.set_ylabel("Số lượng mô hình")
        ax.tick_params(axis="x", rotation=0)

        for container in ax.containers:
            ax.bar_label(container, padding=3)

        self.luu_hinh(
            fig,
            "01_so_luong_model_theo_nam.png",
        )

        # Hình 02: Phân bố nhóm tác vụ

        bang_task = (
            df["task_group"]
            .value_counts()
            .sort_values()
        )

        fig, ax = plt.subplots(figsize=(10, 7))

        bang_task.plot.barh(
            ax=ax,
            color="#3975B7",
        )

        ax.set_title("Phân bố mô hình theo nhóm tác vụ")
        ax.set_xlabel("Số lượng mô hình")
        ax.set_ylabel("Nhóm tác vụ")

        self.luu_hinh(
            fig,
            "02_phan_bo_nhom_tac_vu.png",
        )

        # Hình 03 và 04: Histogram downloads, likes

        for cot, stt in [
            ("downloads", "03"),
            ("likes", "04"),
        ]:

            gia_tri = pd.to_numeric(
                df[cot],
                errors="coerce",
            ).dropna()

            gia_tri = gia_tri[
                (gia_tri >= 0)
                & np.isfinite(gia_tri)
            ]

            if gia_tri.empty:
                raise BangRongError(
                    f"Không có giá trị hợp lệ trong {cot}."
                )

            fig, ax = plt.subplots(figsize=(10, 6))

            sns.histplot(
                np.log1p(gia_tri),
                bins=40,
                ax=ax,
                color="#3975B7",
            )

            ax.set_title(f"Phân bố lượt {cot}")
            ax.set_xlabel(f"ln(1 + {cot})")
            ax.set_ylabel("Số lượng mô hình")

            self.luu_hinh(
                fig,
                f"{stt}_phan_bo_{cot}.png",
            )

    # ==================================================
    # C. CÂU HỎI 1
    # Cơ cấu và sự thay đổi nhóm tác vụ theo thời gian
    # ==================================================

    def ve_ty_trong_theo_nam(
        self,
        bang: pd.DataFrame,
    ) -> None:
        """Vẽ cơ cấu, xu hướng, heatmap và thứ hạng."""

        self.kiem_tra_bang(
            bang,
            [
                "year",
                "task_group",
                "so_luong",
                "ty_trong",
            ],
        )

        pivot = bang.pivot(
            index="year",
            columns="task_group",
            values="ty_trong",
        ).sort_index()

        pivot = pivot.fillna(0)

        # Hình 05: 100% stacked bar

        fig, ax = plt.subplots(figsize=(12, 7))

        pivot.plot.bar(
            stacked=True,
            ax=ax,
            colormap="tab20",
        )

        ax.set_title(
            "Cơ cấu nhóm tác vụ AI theo năm"
        )

        ax.set_xlabel("Năm tạo mô hình")
        ax.set_ylabel("Tỷ trọng (%)")
        ax.set_ylim(0, 100)
        ax.tick_params(axis="x", rotation=0)

        ax.legend(
            title="Nhóm tác vụ",
            bbox_to_anchor=(1.02, 1),
            loc="upper left",
        )

        self.luu_hinh(
            fig,
            "05_co_cau_tac_vu_theo_nam.png",
        )

        # Chọn 10 nhóm có tổng số model cao nhất

        top_task = (
            bang.groupby("task_group")["so_luong"]
            .sum()
            .nlargest(10)
            .index
            .tolist()
        )

        pivot_top = pivot[top_task]

        # Hình 06: Line chart

        fig, ax = plt.subplots(figsize=(12, 7))

        pivot_top.plot(
            ax=ax,
            marker="o",
            linewidth=2,
            colormap="tab10",
        )

        ax.set_title(
            "Xu hướng tỷ trọng Top 10 nhóm tác vụ"
        )

        ax.set_xlabel("Năm tạo mô hình")
        ax.set_ylabel("Tỷ trọng (%)")
        ax.set_xticks(pivot_top.index)

        ax.legend(
            bbox_to_anchor=(1.02, 1),
            loc="upper left",
        )

        self.luu_hinh(
            fig,
            "06_xu_huong_top10_tac_vu.png",
        )

        # Hình 07: Heatmap số lượng model

        pivot_count = bang.pivot(
            index="task_group",
            columns="year",
            values="so_luong",
        ).fillna(0)

        fig, ax = plt.subplots(figsize=(12, 8))

        sns.heatmap(
            pivot_count,
            annot=True,
            fmt=".0f",
            cmap="Blues",
            ax=ax,
        )

        ax.set_title(
            "Số lượng mô hình theo nhóm tác vụ và năm"
        )

        ax.set_xlabel("Năm tạo mô hình")
        ax.set_ylabel("Nhóm tác vụ")

        self.luu_hinh(
            fig,
            "07_heatmap_tac_vu_theo_nam.png",
        )

        # Hình 08: Bump chart

        thu_hang = pivot.where(
            pivot > 0
        ).rank(
            axis=1,
            ascending=False,
            method="min",
        )

        fig, ax = plt.subplots(figsize=(12, 7))

        for task in top_task:
            ax.plot(
                thu_hang.index,
                thu_hang[task],
                marker="o",
                linewidth=2,
                label=task,
            )

        ax.invert_yaxis()

        ax.set_title(
            "Sự thay đổi thứ hạng của các nhóm tác vụ"
        )

        ax.set_xlabel("Năm tạo mô hình")
        ax.set_ylabel("Thứ hạng")
        ax.set_xticks(thu_hang.index)

        ax.legend(
            bbox_to_anchor=(1.02, 1),
            loc="upper left",
        )

        self.luu_hinh(
            fig,
            "08_thu_hang_tac_vu.png",
        )

    # ==================================================
    # D. CÂU HỎI 2
    # So sánh nhóm phổ biến theo downloads và likes
    # ==================================================

    def ve_so_sanh_nhom(
        self,
        bang: pd.DataFrame,
    ) -> None:
        """So sánh cơ cấu hai nhóm phổ biến."""

        self.kiem_tra_bang(
            bang,
            [
                "task_group",
                "ty_trong_downloads",
                "ty_trong_likes",
            ],
        )

        bang = bang.copy()

        # Hình 09: Grouped bar

        pivot = bang.set_index("task_group")[
            [
                "ty_trong_downloads",
                "ty_trong_likes",
            ]
        ]

        pivot = pivot.sort_values(
            "ty_trong_downloads",
            ascending=False,
        )

        fig, ax = plt.subplots(figsize=(13, 7))

        pivot.plot.bar(
            ax=ax,
            color=["#3975B7", "#EE9345"],
        )

        ax.set_title(
            "So sánh cơ cấu Top downloads và Top likes"
        )

        ax.set_xlabel("Nhóm tác vụ")
        ax.set_ylabel("Tỷ trọng (%)")

        ax.legend(
            ["Top downloads", "Top likes"]
        )

        ax.tick_params(axis="x", rotation=45)

        self.luu_hinh(
            fig,
            "09_so_sanh_downloads_likes.png",
        )

        # Hình 10: Diverging bar chart

        bang["chenh_lech"] = (
            bang["ty_trong_downloads"]
            - bang["ty_trong_likes"]
        )

        bang = bang.sort_values("chenh_lech")

        mau = np.where(
            bang["chenh_lech"] >= 0,
            "#3975B7",
            "#EE9345",
        )

        fig, ax = plt.subplots(figsize=(10, 8))

        ax.barh(
            bang["task_group"],
            bang["chenh_lech"],
            color=mau,
        )

        ax.axvline(
            0,
            color="black",
            linewidth=1,
        )

        ax.set_title(
            "Chênh lệch tỷ trọng giữa hai nhóm"
        )

        ax.set_xlabel(
            "Tỷ trọng downloads - likes (điểm %)"
        )

        ax.set_ylabel("Nhóm tác vụ")

        self.luu_hinh(
            fig,
            "10_chenh_lech_downloads_likes.png",
        )

    def ve_tuong_quan(
        self,
        df: pd.DataFrame,
    ) -> None:
        """Vẽ mối liên hệ giữa downloads và likes."""

        self.kiem_tra_bang(
            df,
            ["downloads", "likes", "task_group"],
        )

        bang = df[
            ["downloads", "likes", "task_group"]
        ].copy()

        for cot in ["downloads", "likes"]:
            bang[cot] = pd.to_numeric(
                bang[cot],
                errors="coerce",
            )

        bang = bang.replace(
            [np.inf, -np.inf],
            np.nan,
        ).dropna()

        bang = bang[
            (bang["downloads"] >= 0)
            & (bang["likes"] >= 0)
        ].copy()

        if bang.empty:
            raise BangRongError(
                "Không có dữ liệu hợp lệ để vẽ tương quan."
            )

        bang["log_downloads"] = np.log1p(
            bang["downloads"]
        )

        bang["log_likes"] = np.log1p(
            bang["likes"]
        )

        # Hình 11: Scatter plot

        fig, ax = plt.subplots(figsize=(11, 7))

        sns.scatterplot(
            data=bang,
            x="log_downloads",
            y="log_likes",
            hue="task_group",
            alpha=0.35,
            s=18,
            linewidth=0,
            ax=ax,
        )

        ax.set_title(
            "Mối liên hệ giữa downloads và likes"
        )

        ax.set_xlabel("ln(1 + downloads)")
        ax.set_ylabel("ln(1 + likes)")

        ax.legend(
            bbox_to_anchor=(1.02, 1),
            loc="upper left",
        )

        self.luu_hinh(
            fig,
            "11_tuong_quan_downloads_likes.png",
        )

    # ==================================================
    # E. CÂU HỎI 3
    # Xác định những nhóm tác vụ nổi bật
    # ==================================================

    def ve_ma_tran_noi_bat(
        self,
        bang: pd.DataFrame,
    ) -> None:
        """Vẽ ma trận nổi bật và các chỉ tiêu thành phần."""

        self.kiem_tra_bang(
            bang,
            [
                "task_group",
                "median_downloads",
                "toc_do_tang",
            ],
        )

        bang = bang.copy()

        for cot in [
            "median_downloads",
            "toc_do_tang",
        ]:
            bang[cot] = pd.to_numeric(
                bang[cot],
                errors="coerce",
            )

        bang = bang.replace(
            [np.inf, -np.inf],
            np.nan,
        ).dropna(
            subset=[
                "median_downloads",
                "toc_do_tang",
            ]
        )

        bang = bang[
            bang["median_downloads"] >= 0
        ].copy()

        if bang.empty:
            raise BangRongError(
                "Không có nhóm tác vụ hợp lệ."
            )

        bang["log_median_downloads"] = np.log1p(
            bang["median_downloads"]
        )

        nguong_x = bang[
            "log_median_downloads"
        ].median()

        nguong_y = bang[
            "toc_do_tang"
        ].median()

        # Hình 12: Ma trận nổi bật

        fig, ax = plt.subplots(figsize=(12, 8))

        ax.scatter(
            bang["log_median_downloads"],
            bang["toc_do_tang"],
            s=100,
            color="#3975B7",
            alpha=0.8,
        )

        ax.axvline(
            nguong_x,
            linestyle="--",
            color="gray",
        )

        ax.axhline(
            nguong_y,
            linestyle="--",
            color="gray",
        )

        for _, dong in bang.iterrows():

            ax.annotate(
                str(dong["task_group"]),
                (
                    dong["log_median_downloads"],
                    dong["toc_do_tang"],
                ),
                xytext=(5, 5),
                textcoords="offset points",
                fontsize=9,
            )

        ax.set_title(
            "Ma trận mức độ nổi bật của nhóm tác vụ"
        )

        ax.set_xlabel("ln(1 + median downloads)")
        ax.set_ylabel("Tốc độ tăng trưởng")

        self.luu_hinh(
            fig,
            "12_ma_tran_noi_bat.png",
        )

        # Hình 13: Median downloads

        bang_median = bang.sort_values(
            "median_downloads",
        )

        fig, ax = plt.subplots(figsize=(10, 7))

        ax.barh(
            bang_median["task_group"],
            bang_median["median_downloads"],
            color="#3975B7",
        )

        ax.set_title(
            "Trung vị downloads theo nhóm tác vụ"
        )

        ax.set_xlabel("Median downloads")
        ax.set_ylabel("Nhóm tác vụ")

        self.luu_hinh(
            fig,
            "13_median_downloads.png",
        )

        # Hình 14: Tốc độ tăng trưởng

        bang_tang = bang.sort_values(
            "toc_do_tang",
        )

        mau = np.where(
            bang_tang["toc_do_tang"] >= 0,
            "#29966F",
            "#D95C59",
        )

        fig, ax = plt.subplots(figsize=(10, 7))

        ax.barh(
            bang_tang["task_group"],
            bang_tang["toc_do_tang"],
            color=mau,
        )

        ax.axvline(0, color="black")

        ax.set_title(
            "Tốc độ tăng trưởng theo nhóm tác vụ"
        )

        ax.set_xlabel("Tốc độ tăng trưởng")
        ax.set_ylabel("Nhóm tác vụ")

        self.luu_hinh(
            fig,
            "14_toc_do_tang_truong.png",
        )

    # ==================================================
    # F. BIỂU ĐỒ BỔ TRỢ
    # ==================================================

    def ve_phan_bo_theo_tac_vu(
        self,
        df: pd.DataFrame,
    ) -> None:
        """So sánh phân bố downloads giữa các nhóm."""

        self.kiem_tra_bang(
            df,
            ["task_group", "downloads"],
        )

        bang = df[
            ["task_group", "downloads"]
        ].copy()

        bang["downloads"] = pd.to_numeric(
            bang["downloads"],
            errors="coerce",
        )

        bang = bang.dropna()

        bang = bang[
            (bang["downloads"] >= 0)
            & np.isfinite(bang["downloads"])
        ].copy()

        if bang.empty:
            raise BangRongError(
                "Không có downloads hợp lệ."
            )

        bang["log_downloads"] = np.log1p(
            bang["downloads"]
        )

        thu_tu = (
            bang.groupby("task_group")["downloads"]
            .median()
            .sort_values(ascending=False)
            .index
            .tolist()
        )

        # Hình 15: Box plot

        fig, ax = plt.subplots(figsize=(12, 8))

        sns.boxplot(
            data=bang,
            x="log_downloads",
            y="task_group",
            order=thu_tu,
            showfliers=True,
            color="#80B3DF",
            ax=ax,
        )

        ax.set_title(
            "Phân bố downloads theo nhóm tác vụ"
        )

        ax.set_xlabel("ln(1 + downloads)")
        ax.set_ylabel("Nhóm tác vụ")

        self.luu_hinh(
            fig,
            "15_boxplot_downloads.png",
        )

    # ==================================================
    # G. ĐIỀU PHỐI TOÀN BỘ QUÁ TRÌNH
    # ==================================================

    def chay(
        self,
        df: pd.DataFrame,
        bang_cau1: pd.DataFrame | None = None,
        bang_cau2: pd.DataFrame | None = None,
        bang_cau3: pd.DataFrame | None = None,
    ) -> list[Path]:
        """Điều phối quá trình trực quan hóa."""

        self._danh_sach_hinh.clear()

        self.logger.info(
            "Bắt đầu trực quan hóa dữ liệu."
        )

        self.ve_tong_quan(df)

        if bang_cau1 is not None:
            self.ve_ty_trong_theo_nam(bang_cau1)
        else:
            self.logger.warning(
                "Chưa cung cấp bảng phân tích Câu 1."
            )

        if bang_cau2 is not None:
            self.ve_so_sanh_nhom(bang_cau2)
        else:
            self.logger.warning(
                "Chưa cung cấp bảng phân tích Câu 2."
            )

        self.ve_tuong_quan(df)

        if bang_cau3 is not None:
            self.ve_ma_tran_noi_bat(bang_cau3)
        else:
            self.logger.warning(
                "Chưa cung cấp bảng phân tích Câu 3."
            )

        self.ve_phan_bo_theo_tac_vu(df)

        self.logger.info(
            "Hoàn tất trực quan hóa: %d biểu đồ.",
            len(self._danh_sach_hinh),
        )

        return self.danh_sach_hinh


# ======================================================
# H. PUBLIC API
# ======================================================

def ve_bieu_do(
    df: pd.DataFrame,
    thu_muc_ra: str | Path,
) -> list[Path]:
    """Vẽ biểu đồ mô tả dữ liệu và trả về đường dẫn ảnh."""

    bo_ve = VeBieuDoTacVu(
        thu_muc_ra=thu_muc_ra,
    )

    return bo_ve.chay(df)
