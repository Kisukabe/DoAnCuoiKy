
"""Mô-đun trực quan hóa kết quả phân tích tác vụ AI trên Hugging Face."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")  # Xuất PNG, không cần cửa sổ GUI.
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
        dpi: int | None = None,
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

        self.dpi = dpi if dpi is not None else int(getattr(cau_hinh, "tham_so", {}).get("dpi", 150))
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

    def _ghi_chu_thoi_gian(self, ax: plt.Axes) -> None:
        ngay = getattr(self.cau_hinh, "tham_so", {}).get("ngay_khoa_so")
        if ngay is not None:
            moc = pd.Timestamp(ngay)
            ax.set_xlabel(f"{ax.get_xlabel()} — đến {moc:%d/%m/%Y}")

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
        self._ghi_chu_thoi_gian(ax)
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
                "ty_trong_pct",
            ],
        )

        pivot = bang.pivot(
            index="year",
            columns="task_group",
            values="ty_trong_pct",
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
        self._ghi_chu_thoi_gian(ax)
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
            "Xu hướng tỷ trọng các nhóm tác vụ"
        )

        ax.set_xlabel("Năm tạo mô hình")
        self._ghi_chu_thoi_gian(ax)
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
        self._ghi_chu_thoi_gian(ax)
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
        self._ghi_chu_thoi_gian(ax)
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
                "downloads_share_pct",
                "likes_share_pct",
            ],
        )

        bang = bang.copy()

        # Hình 09: Grouped bar

        pivot = bang.set_index("task_group")[
            [
                "downloads_share_pct",
                "likes_share_pct",
            ]
        ]

        pivot = pivot.sort_values(
            "downloads_share_pct",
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
            bang["downloads_share_pct"]
            - bang["likes_share_pct"]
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

    def ve_co_cau_top(self, bang: pd.DataFrame) -> None:
        """Hình 11: cơ cấu nhóm tác vụ trong Top Likes và Top Downloads."""
        cac_cot = ["likes_share_pct", "downloads_share_pct"]
        self.kiem_tra_bang(bang, ["task_group", *cac_cot])

        pivot = bang.set_index("task_group")[cac_cot].apply(
            pd.to_numeric, errors="coerce"
        ).sort_index()
        if (
            pivot.index.has_duplicates
            or pivot.index.isna().any()
            or not np.isfinite(pivot.to_numpy()).all()
            or (pivot < 0).any().any()
            or not np.allclose(pivot.sum(axis=0), 100, atol=0.1, rtol=0)
        ):
            raise ValueError("Tỷ trọng nhóm tác vụ phải hợp lệ và tổng mỗi mẫu bằng 100%.")

        # Cùng thứ tự và màu nhóm tác vụ như Hình 05.
        mau_nhom = {
            "Audio / Speech": "#1f77b4",
            "Computer Vision": "#ffbb78",
            "Generative Visual": "#d62728",
            "Multimodal": "#8c564b",
            "NLP": "#f7b6d2",
            "Other": "#bcbd22",
            "Unknown": "#9edae5",
        }
        nhan = ["Top Likes", "Top Downloads"]
        for i, cot in enumerate(["likes_count", "downloads_count"]):
            if cot in bang.columns:
                dem = pd.to_numeric(bang[cot], errors="coerce")
                if dem.notna().all() and (dem >= 0).all():
                    nhan[i] += f"\n(n = {dem.sum():,.0f})"

        fig, ax = plt.subplots(figsize=(9, 7))
        day = np.zeros(2)
        for i, (nhom, row) in enumerate(pivot.iterrows()):
            gia_tri = row.to_numpy(dtype=float)
            mau = mau_nhom.get(nhom, plt.get_cmap("tab20")(i % 20))
            cot = ax.bar(
                nhan, gia_tri, bottom=day, width=0.58,
                color=mau, edgecolor="white", linewidth=0.8, label=nhom,
            )
            # Không chèn nhãn vào các đoạn quá nhỏ để tránh chồng chữ.
            r, g, b = matplotlib.colors.to_rgb(mau)
            mau_chu = "white" if 0.299*r + 0.587*g + 0.114*b < 0.52 else "#222222"
            ax.bar_label(
                cot, labels=[f"{v:.2f}%" if v >= 4 else "" for v in gia_tri],
                label_type="center", fontsize=10, color=mau_chu,
            )
            day += gia_tri

        ax.set_title("Cơ cấu nhóm tác vụ AI trong Top Likes và Top Downloads")
        ax.set_ylabel("Tỷ trọng số mô hình (%)")
        ax.set_xlabel("Nhóm mô hình")
        ax.set_ylim(0, 100)
        ax.set_yticks(np.arange(0, 101, 20))
        ax.grid(axis="x", visible=False)
        ax.set_axisbelow(True)
        ax.legend(title="Nhóm tác vụ", bbox_to_anchor=(1.02, 1), loc="upper left")

        # Giữ tên tệp cũ để ghi đè Hình 11 và tương thích notebook/tóm tắt.
        self.luu_hinh(fig, "11_tuong_quan_downloads_likes.png")

    def _co_cau_top_tu_models(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tạo bảng mô tả Top N trong df khi dùng API vẽ độc lập, không có bảng Câu 2."""
        self.kiem_tra_bang(df, ["task_group", "downloads", "likes"])
        data = df[["task_group", "downloads", "likes"]].copy()
        for cot in ["downloads", "likes"]:
            data[cot] = pd.to_numeric(data[cot], errors="coerce")
        data = data.replace([np.inf, -np.inf], np.nan).dropna()
        data = data[(data["downloads"] >= 0) & (data["likes"] >= 0)]
        if data.empty:
            raise BangRongError("Không có dữ liệu hợp lệ để vẽ cơ cấu Top N.")
        n = min(int(getattr(self.cau_hinh, "tham_so", {}).get("top_n_nhom", 10000)), len(data))
        if n < 1:
            raise ValueError("top_n_nhom phải lớn hơn 0.")
        dem = pd.concat([
            data.nlargest(n, "likes")["task_group"].value_counts().rename("likes_count"),
            data.nlargest(n, "downloads")["task_group"].value_counts().rename("downloads_count"),
        ], axis=1).fillna(0).rename_axis("task_group").reset_index()
        for cot in ["likes", "downloads"]:
            dem[f"{cot}_share_pct"] = dem[f"{cot}_count"] / n * 100
        return dem

    # ==================================================
    # E. CÂU HỎI 3
    # Xác định những nhóm tác vụ nổi bật
    # ==================================================

    def ve_ma_tran_noi_bat(self, bang: pd.DataFrame) -> None:
        """Vẽ đúng hai chỉ số và tập task đã đủ điều kiện xếp hạng."""
        x, y = "median_log_downloads", "B2_median_downloads_per_month"
        self.kiem_tra_bang(bang, ["task", x, y, "quadrant", "rank_final", "median_downloads", "B1_cagr_pct"])
        data = bang.replace([np.inf, -np.inf], np.nan).dropna(subset=[x, y]).copy()
        if data.empty:
            raise BangRongError("Không có task đủ điều kiện xếp hạng.")
        fig, ax = plt.subplots(figsize=(14, 8))
        nhan = {"Noi bat": "Nổi bật", "On dinh": "Ổn định", "Moi noi": "Mới nổi", "Ngach": "Ngách"}
        data["nhom"] = data["quadrant"].map(nhan).fillna(data["quadrant"])
        sns.scatterplot(data=data, x=x, y=y, hue="nhom", s=65, ax=ax)
        ax.axvline(data[x].median(), linestyle="--", color="gray")
        ax.axhline(data[y].median(), linestyle="--", color="gray")
        for i, (_, row) in enumerate(data.nsmallest(10, "rank_final").iterrows()):
            ax.annotate(row["task"], (row[x], row[y]), xytext=(5, 5 + 8*(i%3)), textcoords="offset points", fontsize=8)
        ax.set_yscale("symlog", linthresh=1)
        ax.set(title="Ma trận nổi bật theo tác vụ (task đủ điều kiện)", xlabel="Trung vị ln(1 + downloads)", ylabel="B2: trung vị downloads/tháng (trục symlog)")
        ax.legend(title="Phân nhóm")
        self.luu_hinh(fig, "12_ma_tran_noi_bat.png")
        top = data.nsmallest(15, "rank_final").sort_values("median_downloads")
        fig, ax = plt.subplots(figsize=(11, 8))
        ax.barh(top["task"], top["median_downloads"], color="#3975B7")
        ax.set(title="Trung vị downloads — 15 task xếp hạng cao", xlabel="Median downloads", ylabel="Task")
        self.luu_hinh(fig, "13_median_downloads.png")
        b1 = data.dropna(subset=["B1_cagr_pct"]).nlargest(15, "B1_cagr_pct").sort_values("B1_cagr_pct")
        if not b1.empty:
            fig, ax = plt.subplots(figsize=(11, 8))
            ax.barh(b1["task"], b1["B1_cagr_pct"], color=np.where(b1["B1_cagr_pct"] >= 0, "#29966F", "#D95C59"))
            ax.axvline(0, color="black", linewidth=1)
            ax.set(title="B1: CAGR trung vị downloads giữa các cohort (15 task cao nhất)", xlabel="CAGR (%) — không phải tăng trưởng lượt tải theo thời gian", ylabel="Task")
            self.luu_hinh(fig, "14_toc_do_tang_truong.png")
        else:
            self.logger.warning("Không có B1 hợp lệ; bỏ qua hình 14.")

    # ==================================================
    # F. BIỂU ĐỒ BỔ TRỢ
    # ==================================================

    def ve_boxplot_theo_research_status(
        self,
        df: pd.DataFrame,
        cot: str,
        ten_bieu_do: str,
        bang_thong_ke: pd.DataFrame | None = None,
    ) -> None:
        """Vẽ boxplot cho một cột số theo linked/unlinked, kèm Q1/median/Q3."""
        self.kiem_tra_bang(
            df,
            ["research_status", cot],
        )

        bang = df[
            ["research_status", cot]
        ].copy()
        bang[cot] = pd.to_numeric(
            bang[cot],
            errors="coerce",
        )
        bang = bang.loc[
            bang["research_status"].isin(["linked", "unlinked"])
            & bang[cot].notna()
            & bang[cot].ge(0)
            & np.isfinite(bang[cot])
        ].copy()
        if bang.empty:
            raise BangRongError(
                f"Không có dữ liệu {cot} hợp lệ theo research_status."
            )

        if bang_thong_ke is None:
            duong_dan_thong_ke = Path("ket_qua/bang/cau4_thong_ke_lien_ket_nghien_cuu.csv")
            if hasattr(self, "cau_hinh") and getattr(self.cau_hinh, "duong_dan", None):
                duong_dan_thong_ke = (
                    self.cau_hinh.duong_dan.get("bang", Path("ket_qua/bang"))
                    / "cau4_thong_ke_lien_ket_nghien_cuu.csv"
                )
            if duong_dan_thong_ke.is_file():
                bang_thong_ke = pd.read_csv(
                    duong_dan_thong_ke,
                    encoding="utf-8-sig",
                )

        cot_thong_ke = {
            "downloads": ("downloads_q1", "downloads_median", "downloads_q3"),
            "likes": ("likes_q1", "likes_median", "likes_q3"),
            "downloads_per_month": (
                "downloads_per_month_q1",
                "downloads_per_month_median",
                "downloads_per_month_q3",
            ),
        }
        if cot not in cot_thong_ke:
            cot_thong_ke[cot] = (
                f"{cot}_q1",
                f"{cot}_median",
                f"{cot}_q3",
            )
        q1_cot, median_cot, q3_cot = cot_thong_ke[cot]
        thong_ke = {}
        if bang_thong_ke is not None:
            thong_ke_day_du = {
                "research_status",
                q1_cot,
                median_cot,
                q3_cot,
            }.issubset(bang_thong_ke.columns)
            if thong_ke_day_du:
                thong_ke = (
                    bang_thong_ke
                    .set_index("research_status")
                    [[q1_cot, median_cot, q3_cot]]
                    .to_dict("index")
                )

        fig, ax = plt.subplots(figsize=(9, 7))
        sns.boxplot(
            data=bang,
            x="research_status",
            y=cot,
            hue="research_status",
            order=["linked", "unlinked"],
            showfliers=False,
            width=0.55,
            palette={"linked": "#3975B7", "unlinked": "#D95C59"},
            legend=False,
            ax=ax,
        )

        nhan_cot = cot.replace("_", " ").title()
        ax.set_title(
            f"Boxplot {nhan_cot} theo Research Status",
            fontsize=14,
            pad=14,
        )
        ax.set_xlabel("Research Status")
        ax.set_ylabel(nhan_cot)

        whisker_tren = []
        whisker_duoi = []
        for status in ("linked", "unlinked"):
            values = bang.loc[
                bang["research_status"].eq(status),
                cot,
            ]
            if values.empty:
                continue
            q1 = float(values.quantile(0.25))
            q3 = float(values.quantile(0.75))
            iqr = q3 - q1
            upper_limit = q3 + 1.5 * iqr
            lower_limit = q1 - 1.5 * iqr
            values_inlier = values.loc[values.le(upper_limit)]
            whisker_tren.append(
                float(values_inlier.max()) if not values_inlier.empty else q3
            )
            values_lower = values.loc[values.ge(lower_limit)]
            whisker_duoi.append(
                float(values_lower.min()) if not values_lower.empty else q1
            )

        y_max = max(whisker_tren, default=1.0)
        y_min = min(whisker_duoi, default=0.0)
        y_range = y_max - y_min
        ax.set_ylim(
            y_min - y_range * 0.25,
            y_max + y_range * 0.10,
        )

        for position, status in enumerate(["linked", "unlinked"]):
            values = bang.loc[
                bang["research_status"].eq(status),
                cot,
            ]
            if status in thong_ke:
                q1 = float(thong_ke[status][q1_cot])
                median = float(thong_ke[status][median_cot])
                q3 = float(thong_ke[status][q3_cot])
            else:
                q1 = float(values.quantile(0.25))
                median = float(values.median())
                q3 = float(values.quantile(0.75))

            for label, value in (
                ("Q1", q1),
                ("Median", median),
                ("Q3", q3),
            ):
                ax.text(
                    position,
                    value,
                    f"{label}: {value:,.1f}",
                    ha="center",
                    va="bottom",
                    fontsize=9,
                    fontweight="bold",
                    color="#1F2937",
                    bbox={
                        "boxstyle": "round,pad=0.18",
                        "facecolor": "white",
                        "edgecolor": "none",
                        "alpha": 0.82,
                    },
                )

        ax.ticklabel_format(axis="y", style="plain")
        ax.get_yaxis().set_major_formatter(
            plt.FuncFormatter(lambda value, _: f"{value:,.0f}")
        )
        self.luu_hinh(fig, ten_bieu_do)

    def ve_boxplot_downloads_theo_research_status(
        self,
        df: pd.DataFrame,
    ) -> None:
        """Wrapper vẽ boxplot downloads."""
        self.ve_boxplot_theo_research_status(
            df,
            cot="downloads",
            ten_bieu_do="cau4_boxplot_downloads.png",
        )

    def ve_boxplot_likes_theo_research_status(
        self,
        df: pd.DataFrame,
    ) -> None:
        """Wrapper vẽ boxplot likes."""
        self.ve_boxplot_theo_research_status(
            df,
            cot="likes",
            ten_bieu_do="cau4_boxplot_likes.png",
        )

    def ve_phan_bo_theo_tac_vu(
        self,
        df: pd.DataFrame,
    ) -> None:
        """So sánh phân bố downloads giữa các task."""

        self.kiem_tra_bang(
            df,
            ["task", "downloads"],
        )

        bang = df[
            ["task", "downloads"]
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

        top_n = int(getattr(self.cau_hinh, "tham_so", {}).get("top_task", 15))
        top = df["task"].value_counts().head(top_n).index
        bang = bang[bang["task"].isin(top)]
        if bang.empty:
            raise BangRongError("Không có downloads hợp lệ trong Top task.")
        thu_tu = (
            bang.groupby("task")["downloads"]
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
            y="task",
            order=thu_tu,
            showfliers=True,
            color="#80B3DF",
            ax=ax,
        )

        ax.set_title(
            "Phân bố downloads theo Top task"
        )

        ax.set_xlabel("ln(1 + downloads)")
        ax.set_ylabel("Task")

        self.luu_hinh(
            fig,
            "15_boxplot_downloads.png",
        )

    def ve_bang_bo_sung(self, cac_bang: dict[str, pd.DataFrame]) -> None:
        """Vẽ thêm kết quả EDA từ các bảng phân tích, không tính lại chỉ số."""
        for ten, cot_thoi_gian, file, title in [
            ("cau1_ty_trong_top15_task_theo_nam", "year", "16_top_task_theo_nam.png", "Tỷ trọng Top task theo năm"),
            ("cau1_ty_trong_theo_quy", "quarter", "17_top_task_theo_quy.png", "Tỷ trọng Top task theo quý"),
        ]:
            if ten not in cac_bang:
                continue
            bang = cac_bang[ten]
            self.kiem_tra_bang(bang, ["task", cot_thoi_gian, "ty_trong_pct"])
            pivot = bang.pivot(index=cot_thoi_gian, columns="task", values="ty_trong_pct").sort_index()
            fig, ax = plt.subplots(figsize=(14, 7))
            pivot.plot(ax=ax, marker="o", linewidth=1.5)
            ax.set(title=title, xlabel="Năm" if cot_thoi_gian == "year" else "Quý", ylabel="Tỷ trọng (%) trên toàn mẫu từng kỳ")
            self._ghi_chu_thoi_gian(ax)
            ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left")
            self.luu_hinh(fig, file)
        ten = "cau2_kiem_tra_do_nhay"
        if ten in cac_bang:
            bang = cac_bang[ten]
            self.kiem_tra_bang(bang, ["task_group", "sample", "chenh_lech_pp"])
            fig, ax = plt.subplots(figsize=(10, 6))
            sns.heatmap(bang.pivot(index="task_group", columns="sample", values="chenh_lech_pp"), annot=True, fmt=".2f", center=0, cmap="RdBu_r", ax=ax)
            ax.set_title("Độ nhạy chênh lệch tỷ trọng (điểm phần trăm)")
            self.luu_hinh(fig, "18_do_nhay_co_mau.png")
        ten = "cau2_tuong_quan_spearman"
        if ten in cac_bang:
            bang = cac_bang[ten].sort_values("spearman")
            self.kiem_tra_bang(bang, ["task_group", "spearman"])
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.barh(bang["task_group"], bang["spearman"], color="#3975B7")
            ax.axvline(0, color="black", linewidth=1)
            ax.set(xlim=(-1, 1), title="Tương quan hạng Spearman", xlabel="Spearman rho")
            self.luu_hinh(fig, "19_spearman.png")
        ten = "cau3_xep_hang_va_do_ben"
        if ten in cac_bang:
            bang = cac_bang[ten]
            self.kiem_tra_bang(bang, ["task", "rank_final", "rank_sau_loai"])
            top = bang.nsmallest(15, "rank_final").sort_values("rank_final", ascending=False)
            fig, ax = plt.subplots(figsize=(11, 8))
            for i, (_, row) in enumerate(top.iterrows()):
                ax.plot([row["rank_final"], row["rank_sau_loai"]], [i, i], color="gray")
            ax.scatter(top["rank_final"], range(len(top)), label="Gốc", color="#3975B7")
            ax.scatter(top["rank_sau_loai"], range(len(top)), label="Sau loại outlier", color="#EE9345", marker="x")
            ax.set_yticks(range(len(top)), top["task"])
            ax.set(title="Độ bền thứ hạng Top 15", xlabel="Thứ hạng (1 là tốt nhất)")
            ax.legend()
            self.luu_hinh(fig, "20_do_ben_xep_hang.png")

    # ==================================================
    # G. ĐIỀU PHỐI TOÀN BỘ QUÁ TRÌNH
    # ==================================================

    def chay(
        self,
        df: pd.DataFrame,
        bang_cau1: pd.DataFrame | None = None,
        bang_cau2: pd.DataFrame | None = None,
        bang_cau3: pd.DataFrame | None = None,
        *,
        cac_bang: dict[str, pd.DataFrame] | None = None,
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

        # Pipeline chính sử dụng bảng đã phân tích, không chọn lại Top N.
        # API độc lập chỉ tổng hợp mô tả trên DataFrame được cung cấp.
        if bang_cau2 is None:
            self.ve_co_cau_top(self._co_cau_top_tu_models(df))
        else:
            self.ve_co_cau_top(bang_cau2)

        if bang_cau3 is not None:
            self.ve_ma_tran_noi_bat(bang_cau3)
        else:
            self.logger.warning(
                "Chưa cung cấp bảng phân tích Câu 3."
            )

        if "task" in df.columns:
            self.ve_phan_bo_theo_tac_vu(df)
        elif bang_cau3 is not None:
            raise ThieuCotError("Thiếu task để vẽ boxplot Câu 3.")
        if "research_status" in df.columns:
            self.ve_boxplot_downloads_theo_research_status(df)
            self.ve_boxplot_likes_theo_research_status(df)
            self.ve_boxplot_theo_research_status(
                df,
                cot="downloads_per_month",
                ten_bieu_do="cau4_boxplot_downloads_per_month.png",
            )
        if cac_bang is not None:
            self.ve_bang_bo_sung(cac_bang)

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
