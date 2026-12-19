"""Khung mô-đun phân tích EDA (Phần B — Câu 1, 2, 3, 4)."""

from __future__ import annotations

from pathlib import Path
from typing import Any
import logging
from .lop_co_so import (
    BangRongError,
    DuLieuKhongHopLeError,
    LopCoSo,
    ThieuCotError,
    thiet_lap_logger,
)

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu

class PhanTichTacVu(LopCoSo):
    """Tổng hợp bảng số liệu trả lời Câu 1, Câu 2, Câu 3 và xuất ket_qua/bang/*.csv."""
    def __init__(self, cau_hinh, logger: logging.Logger | None = None):
        if logger is None:
            logger = thiet_lap_logger(duong_dan=cau_hinh.duong_dan["nhat_ky"])
        super().__init__(cau_hinh, logger)
        self.tham_so = cau_hinh.tham_so

    # Các phương thức hỗ trợ dùng chung

    @staticmethod
    def _chia_an_toan(
    tu: pd.Series | float,
    mau: pd.Series | float
        ) -> pd.Series | float:
        """Chia an toàn, tránh chia cho 0."""

        if isinstance(mau, pd.Series):
            return tu / mau.replace(0, np.nan)

        if mau == 0:
            return np.nan

        return tu / mau

    def _co_cau_thoi_gian(self, df: pd.DataFrame, nhom: str, thoi_gian: str) -> pd.DataFrame:
        """Tính cơ cấu theo năm hoặc theo quý"""

        dem = pd.crosstab(
            df[nhom],
            df[thoi_gian]
        ).sort_index(axis=1)

        # Tổng số mô hình thuộc từng năm/quý
        tong = dem.sum(axis=0)

        # Tính tỷ trọng trên toàn bộ mẫu
        ty_trong = dem.div(
            tong.replace(0, np.nan),
            axis=1
        ) * 100

        dem = dem.stack().rename("so_luong")
        ty_trong = ty_trong.stack().rename(
            "ty_trong_pct"
        )

        ket_qua = pd.concat(
            [dem, ty_trong], axis=1
        ).reset_index()

        return ket_qua

    def ty_trong_theo_nam(self, df: pd.DataFrame) -> pd.DataFrame:
        """Câu 1: Pivot số lượng và tỷ trọng (%) theo task_group × year."""
        return self._co_cau_thoi_gian(
            df, "task_group", "year"
        )

    def _bien_dong_ty_trong(
        self,
        bang: pd.DataFrame,
        nhom: str
    ) -> pd.DataFrame:
        """Tính biến động tỷ trọng giữa các năm."""

        pivot = bang.pivot(
            index=nhom,
            columns="year",
            values="ty_trong_pct"
        ).sort_index(axis=1)

        cac_nam = pivot.columns.tolist()
        if not cac_nam:
            return pd.DataFrame(columns=[nhom, "delta_total_pp"])

        ket_qua = pivot.copy()

        # Biến động giữa hai năm liền kề
        for nam_truoc, nam_sau in zip(
            cac_nam[:-1], cac_nam[1:]
        ):
            ket_qua[
                f"delta_{nam_truoc}_{nam_sau}_pp"
            ] = pivot[nam_sau] - pivot[nam_truoc]

        # Biến động toàn giai đoạn
        ket_qua["delta_total_pp"] = (
            pivot[cac_nam[-1]]
            - pivot[cac_nam[0]]
        )

        return (
            ket_qua
            .sort_values(
                "delta_total_pp",
                ascending=False
            )
            .reset_index()
        )
    def _kiem_tra_do_nhay(
        self,
        df: pd.DataFrame,
        df_dl: pd.DataFrame,
        df_like: pd.DataFrame
    ) -> pd.DataFrame:
        """So sánh tỷ trọng trên ba tập dữ liệu."""

        cac_tap = {
            "models_clean": df,
            "models_top_downloads": df_dl,
            "models_top_likes": df_like
        }

        cac_bang = []

        for ten, du_lieu in cac_tap.items():
            bang = self.ty_trong_theo_nam(du_lieu)
            bang["dataset"] = ten
            cac_bang.append(bang)

        return pd.concat(
            cac_bang,
            ignore_index=True
        )

    def _chon_top_n(
        self,
        df_dl: pd.DataFrame,
        df_like: pd.DataFrame,
        top_n: int
    ) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Lấy hai nhóm mô hình cùng cỡ mẫu."""

        df_dl = df_dl.dropna(subset=["downloads"])
        df_like = df_like.dropna(subset=["likes"])
        n_max = min(len(df_dl), len(df_like))
        if not 1 <= top_n <= n_max:
            raise ValueError(f"top_n phải nằm trong khoảng 1–{n_max}.")
        top_dl = df_dl.sort_values(["downloads", "id"], ascending=[False, True]).head(top_n)
        top_like = df_like.sort_values(["likes", "id"], ascending=[False, True]).head(top_n)

        return top_dl, top_like

    def so_sanh_hai_nhom(
        self,
        df_dl: pd.DataFrame,
        df_like: pd.DataFrame
    ) -> pd.DataFrame:
        """So sánh cơ cấu task_group giữa hai nhóm.

        Tham so:
            df_dl: Nhóm mô hình có lượt tải cao.
            df_like: Nhóm mô hình có lượt thích cao.

        Tra ve:
            DataFrame so sánh tỷ trọng hai nhóm.
        """

        return self._so_sanh_co_cau(
            df_dl, df_like, "task_group"
        )

    def _so_sanh_co_cau(
        self,
        df_dl: pd.DataFrame,
        df_like: pd.DataFrame,
        nhom: str
    ) -> pd.DataFrame:
        """So sánh tỷ trọng theo task hoặc task_group."""

        dl_count = df_dl[nhom].value_counts()
        like_count = df_like[nhom].value_counts()

        bang = pd.concat(
            [
                dl_count.rename("downloads_count"),
                like_count.rename("likes_count")
            ],
            axis=1
        ).fillna(0)

        bang["downloads_share_pct"] = (
            bang["downloads_count"]
            / (len(df_dl) or np.nan) * 100
        )

        bang["likes_share_pct"] = (
            bang["likes_count"]
            / (len(df_like) or np.nan) * 100
        )

        bang["chenh_lech_pp"] = (
            bang["downloads_share_pct"]
            - bang["likes_share_pct"]
        )

        bang["ty_so_ty_trong"] = (
            self._chia_an_toan(
                bang["downloads_share_pct"],
                bang["likes_share_pct"]
            )
        )

        return (
            bang
            .sort_values(
                "chenh_lech_pp",
                ascending=False
            )
            .rename_axis(nhom)
            .reset_index()
        )
    def _do_chong_lan(
        self,
        df_dl: pd.DataFrame,
        df_like: pd.DataFrame,
        cot_id: str
    ) -> pd.DataFrame:
        """Tính mức độ chồng lấn và chỉ số Jaccard."""

        a = set(df_dl[cot_id].dropna())
        b = set(df_like[cot_id].dropna())

        giao = a & b
        hop = a | b

        return pd.DataFrame([{
            "n_downloads": len(a),
            "n_likes": len(b),
            "n_overlap": len(giao),
            "n_union": len(hop),
            "n_only_downloads": len(a - b),
            "n_only_likes": len(b - a),
            "jaccard": (
                len(giao) / len(hop)
                if hop else np.nan
            )
        }])

    def _so_sanh_tach_biet(self, df_dl, df_like, cot_id):
        """So sánh hai tập sau khi loại các mô hình giao nhau."""
        giao = set(df_dl[cot_id]) & set(df_like[cot_id])
        return self._so_sanh_co_cau(
            df_dl.loc[~df_dl[cot_id].isin(giao)],
            df_like.loc[~df_like[cot_id].isin(giao)],
            "task_group"
        )

    def _so_sanh_theo_nam(
        self,
        df_dl: pd.DataFrame,
        df_like: pd.DataFrame
    ) -> pd.DataFrame:
        """Kiểm soát yếu tố năm tạo mô hình."""

        cac_nam = sorted(
            set(df_dl["year"])
            | set(df_like["year"])
        )

        cac_bang = []

        for nam in cac_nam:
            dl = df_dl[df_dl["year"] == nam]
            like = df_like[df_like["year"] == nam]

            bang = self._so_sanh_co_cau(
                dl, like, "task_group"
            )

            bang["year"] = nam
            cac_bang.append(bang)

        return pd.concat(
            cac_bang,
            ignore_index=True
        )

    def _tuong_quan_spearman(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Tính tương quan hạng downloads và likes."""

        def tinh_rho(data: pd.DataFrame) -> float:
            cap = data[
                ["downloads", "likes"]
            ].dropna()

            # Pearson trên thứ hạng tương đương Spearman
            return float(
                cap["downloads"].rank().corr(
                    cap["likes"].rank()
                )
            )

        ket_qua = [{
            "task_group": "All",
            "spearman": tinh_rho(df)
        }]

        for nhom, data in df.groupby("task_group"):
            ket_qua.append({
                "task_group": nhom,
                "spearman": tinh_rho(data)
            })

        return pd.DataFrame(ket_qua)

    def _thong_ke_mo_ta(
        self,
        df: pd.DataFrame,
        nhom: str
    ) -> pd.DataFrame:
        """Tính thống kê mô tả lượt tải."""

        cac_bang = []

        for cot in ["downloads", "downloads_all"]:

            bang = (
                df.groupby(nhom)[cot]
                .agg(
                    n="count",
                    median="median",
                    mean="mean",
                    std="std",
                    q1=lambda x: x.quantile(0.25),
                    q3=lambda x: x.quantile(0.75),
                    total="sum"
                )
                .reset_index()
            )

            bang["iqr"] = bang["q3"] - bang["q1"]
            bang["chi_so"] = cot

            cac_bang.append(bang)

        return pd.concat(
            cac_bang,
            ignore_index=True
        )

    @staticmethod
    def thong_ke_lien_ket_nghien_cuu(
        models: pd.DataFrame,
    ) -> pd.DataFrame:
        """So sánh mô tả giữa model linked và unlinked theo research_status."""
        if not isinstance(models, pd.DataFrame):
            raise DuLieuKhongHopLeError("Models phải là DataFrame")
        cac_cot = [
            "research_status",
            "downloads",
            "likes",
            "downloads_per_month",
            "age_months",
        ]
        thieu = [cot for cot in cac_cot if cot not in models.columns]
        if thieu:
            raise ThieuCotError(
                f"Models thiếu cột: {', '.join(thieu)}"
            )

        data = models.copy()
        data["research_status"] = data["research_status"].astype("string")
        tong_model = len(data)

        def q1(series: pd.Series) -> float:
            return float(series.quantile(0.25))

        def q3(series: pd.Series) -> float:
            return float(series.quantile(0.75))

        rows: list[dict[str, Any]] = []
        for status in ("linked", "unlinked"):
            nhom = data.loc[data["research_status"].eq(status)]
            downloads = nhom["downloads"].dropna()
            likes = nhom["likes"].dropna()
            downloads_per_month = nhom["downloads_per_month"].dropna()
            age_months = nhom["age_months"].dropna()

            download_q1 = q1(downloads) if not downloads.empty else float("nan")
            download_q3 = q3(downloads) if not downloads.empty else float("nan")
            likes_q1 = q1(likes) if not likes.empty else float("nan")
            likes_q3 = q3(likes) if not likes.empty else float("nan")
            dpm_q1 = q1(downloads_per_month) if not downloads_per_month.empty else float("nan")
            dpm_q3 = q3(downloads_per_month) if not downloads_per_month.empty else float("nan")

            rows.append({
                "research_status": status,
                "n_models": len(nhom),
                "ti_trong_pct": (len(nhom) / tong_model * 100) if tong_model else 0.0,
                "downloads_mean": float(downloads.mean()) if not downloads.empty else float("nan"),
                "downloads_median": float(downloads.median()) if not downloads.empty else float("nan"),
                "downloads_q1": download_q1,
                "downloads_q3": download_q3,
                "downloads_iqr": download_q3 - download_q1 if not downloads.empty else float("nan"),
                "downloads_sd": float(downloads.std()) if len(downloads) > 1 else float("nan"),
                "likes_mean": float(likes.mean()) if not likes.empty else float("nan"),
                "likes_median": float(likes.median()) if not likes.empty else float("nan"),
                "likes_q1": likes_q1,
                "likes_q3": likes_q3,
                "likes_iqr": likes_q3 - likes_q1 if not likes.empty else float("nan"),
                "likes_sd": float(likes.std()) if len(likes) > 1 else float("nan"),
                "downloads_per_month_mean": float(downloads_per_month.mean()) if not downloads_per_month.empty else float("nan"),
                "downloads_per_month_median": float(downloads_per_month.median()) if not downloads_per_month.empty else float("nan"),
                "downloads_per_month_q1": dpm_q1,
                "downloads_per_month_q3": dpm_q3,
                "downloads_per_month_iqr": dpm_q3 - dpm_q1 if not downloads_per_month.empty else float("nan"),
                "age_months_mean": float(age_months.mean()) if not age_months.empty else float("nan"),
                "age_months_median": float(age_months.median()) if not age_months.empty else float("nan"),
            })

        return pd.DataFrame(rows)

    @staticmethod
    def chuan_hoa_alpha_mann_whitney(alpha: object = None) -> float:
        """Trả về alpha hợp lệ; dùng 0.05 cho giá trị thiếu hoặc không hợp lệ."""
        try:
            gia_tri = float(alpha)
        except (TypeError, ValueError):
            return 0.05

        if not np.isfinite(gia_tri) or not 0 < gia_tri < 1:
            return 0.05
        return gia_tri

    @classmethod
    def kiem_dinh_mann_whitney(
        cls,
        models: pd.DataFrame,
        metric: str,
        alpha: object = None,
    ) -> pd.DataFrame:
        """Kiểm định Mann-Whitney U cho linked và unlinked trên một metric."""
        if not isinstance(models, pd.DataFrame):
            raise DuLieuKhongHopLeError("Models phải là DataFrame")

        cac_cot = ["research_status", metric]
        thieu = [cot for cot in cac_cot if cot not in models.columns]
        if thieu:
            raise ThieuCotError(
                f"Models thiếu cột: {', '.join(thieu)}"
            )

        data = models.copy()
        data["research_status"] = data["research_status"].astype("string").str.lower()

        linked = pd.to_numeric(
            data.loc[data["research_status"].eq("linked"), metric],
            errors="coerce",
        )
        unlinked = pd.to_numeric(
            data.loc[data["research_status"].eq("unlinked"), metric],
            errors="coerce",
        )
        linked = linked[np.isfinite(linked)].dropna()
        unlinked = unlinked[np.isfinite(unlinked)].dropna()

        muc_alpha = cls.chuan_hoa_alpha_mann_whitney(alpha)
        if linked.empty or unlinked.empty:
            u_statistic = float("nan")
            p_value = float("nan")
        else:
            ket_qua = mannwhitneyu(
                linked,
                unlinked,
                alternative="two-sided",
                method="auto",
            )
            u_statistic = float(ket_qua.statistic)
            p_value = float(ket_qua.pvalue)

        ket_qua_csv = pd.DataFrame([{
            "metric": metric,
            "hypothesis": "F_L = F_U",
            "alternative": "two-sided",
            "n_linked": int(len(linked)),
            "n_unlinked": int(len(unlinked)),
            "u_statistic": u_statistic,
            "p_value": p_value,
            "alpha": muc_alpha,
            "reject_h0": bool(p_value < muc_alpha) if np.isfinite(p_value) else None,
        }])
        return ket_qua_csv

    @classmethod
    def kiem_dinh_lien_ket_nghien_cuu(
        cls,
        models: pd.DataFrame,
        alpha: object = None,
    ) -> pd.DataFrame:
        """Chạy Mann-Whitney U cho downloads, likes và downloads_per_month."""
        cac_bang = [
            cls.kiem_dinh_mann_whitney(models, metric, alpha)
            for metric in ("downloads", "likes", "downloads_per_month")
        ]
        return pd.concat(cac_bang, ignore_index=True)

    def _proxy_b1(
        self,
        df: pd.DataFrame,
        nhom: str,
        nam_dau: int,
        nam_cuoi: int
    ) -> pd.DataFrame:
        """Tính trung vị cohort, YoY và CAGR."""

        pivot = (
            df.groupby([nhom, "year"])["downloads"]
            .median()
            .unstack("year")
            .sort_index(axis=1)
        )

        ket_qua = pivot.add_prefix(
            "median_downloads_"
        )

        # Tính tỷ lệ thay đổi giữa các cohort
        yoy = pivot.pct_change(
            axis=1,
            fill_method=None
        ) * 100

        yoy = yoy.replace(
            [np.inf, -np.inf], np.nan
        ).add_prefix("yoy_pct_")

        ket_qua = ket_qua.join(yoy)

        dau = pivot.reindex(
            columns=[nam_dau]
        )[nam_dau]

        cuoi = pivot.reindex(
            columns=[nam_cuoi]
        )[nam_cuoi]

        ty_so = self._chia_an_toan(cuoi, dau)
        if nam_cuoi <= nam_dau:
            raise ValueError("CAGR yêu cầu năm cuối lớn hơn năm đầu.")

        ket_qua["B1_cagr_pct"] = (
            ty_so.pow(
                1 / (nam_cuoi - nam_dau)
            ) - 1
        ) * 100

        return ket_qua.reset_index()

    def _proxy_b2(
        self,
        df: pd.DataFrame,
        nhom: str
    ) -> pd.DataFrame:
        """Tính trung vị tốc độ tích lũy lượt tải."""

        hop_le = df.loc[
            df["age_months"] >= 1
        ]

        return (
            hop_le.groupby(nhom)
            ["downloads_per_month"]
            .agg(
                B2_median_downloads_per_month="median",
                B2_n="count"
            )
            .reset_index()
        )


    def _proxy_b3(
        self,
        df: pd.DataFrame,
        nhom: str
    ) -> pd.DataFrame:
        """Tính thị phần lượt tải theo cohort năm."""

        pivot = df.pivot_table(
            index=nhom,
            columns="year",
            values="downloads",
            aggfunc="sum",
            fill_value=0
        ).sort_index(axis=1)

        share = pivot.div(
            pivot.sum(axis=0).replace(0, np.nan),
            axis=1
        ) * 100

        ket_qua = share.add_prefix(
            "B3_share_pct_"
        )

        delta = share.diff(
            axis=1
        ).add_prefix("B3_delta_pp_")

        ket_qua = ket_qua.join(delta)

        ket_qua["B3_delta_total_pp"] = (
            share.iloc[:, -1] - share.iloc[:, 0] if len(share.columns) else np.nan
        )

        return ket_qua.reset_index()

    def _muc_do_tap_trung(
        self,
        df: pd.DataFrame,
        nhom: str
    ) -> pd.DataFrame:
        """Tính tỷ trọng lượt tải của 5 model đứng đầu."""

        tong = (
            df.groupby(nhom)["downloads"]
            .sum()
        )

        top5 = (
            df.sort_values(
                "downloads",
                ascending=False
            )
            .groupby(nhom)
            .head(5)
            .groupby(nhom)["downloads"]
            .sum()
        )

        share = self._chia_an_toan(
            top5, tong
        ) * 100

        return (
            share
            .rename("top5_model_share_%")
            .reset_index()
        )

    def trung_vi_va_toc_do_tang(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Tổng hợp trung vị và proxy tăng trưởng.

        Tham so:
            df: Dữ liệu mô hình đã làm sạch.

        Tra ve:
            DataFrame thống kê theo từng tác vụ.
        """

        return self._tong_hop_proxy(df, "task")

    def _tong_hop_proxy(
        self,
        df: pd.DataFrame,
        nhom: str
    ) -> pd.DataFrame:
        """Tổng hợp các proxy theo task/task_group."""


        nam_dau = pd.Timestamp(
            self.tham_so["ngay_bat_dau"]
        ).year

        ngay_khoa_so = pd.Timestamp(
            self.tham_so["ngay_khoa_so"]
        )

        nam_cuoi = (
            ngay_khoa_so.year
            if ngay_khoa_so.month == 12
            and ngay_khoa_so.day == 31
            else ngay_khoa_so.year - 1
        )

        bang = (
            df.groupby(nhom)
            .agg(
                n=("downloads", "count"),
                median_downloads=(
                    "downloads", "median"
                ),
                median_downloads_all=(
                    "downloads_all", "median"
                ),
                median_log_downloads=(
                    "log_downloads", "median"
                )
            )
            .reset_index()
        )

        b1 = self._proxy_b1(
            df, nhom, nam_dau, nam_cuoi
        )

        b2 = self._proxy_b2(df, nhom)
        b3 = self._proxy_b3(df, nhom)

        tap_trung = self._muc_do_tap_trung(
            df, nhom
        )

        for bang_phu in [b1, b2, b3, tap_trung]:
            bang = bang.merge(
                bang_phu,
                on=nhom,
                how="left",
                validate="one_to_one"
            )

        return bang

    def _xep_hang(
        self,
        bang: pd.DataFrame,
        so_model_toi_thieu: int
    ) -> pd.DataFrame:
        """Xếp hạng tổng hợp và phân nhóm nổi bật."""

        x = "median_log_downloads"
        y = "B2_median_downloads_per_month"

        kq = bang.loc[
            (bang["n"] >= so_model_toi_thieu) & (bang["B2_n"] >= so_model_toi_thieu) & bang["task"].ne("no_pipeline_tag")
        ].dropna(subset=[x, y]).copy()

        kq["rank_downloads"] = (
            kq["median_downloads"]
            .rank(ascending=False, method="min")
        )

        kq["rank_growth"] = (
            kq[y].rank(
                ascending=False,
                method="min"
            )
        )

        kq["rank_score"] = (
            kq["rank_downloads"]
            + kq["rank_growth"]
        ) / 2

        kq["rank_final"] = (
            kq["rank_score"]
            .rank(method="min")
        )

        nguong_x = kq[x].median()
        nguong_y = kq[y].median()

        cao_x = kq[x] >= nguong_x
        cao_y = kq[y] >= nguong_y

        kq["quadrant"] = np.select(
            [
                cao_x & cao_y,
                cao_x & ~cao_y,
                ~cao_x & cao_y,
                ~cao_x & ~cao_y
            ],
            [
                "Noi bat",
                "On dinh",
                "Moi noi",
                "Ngach"
            ],
            default="Khong xac dinh"
        )

        return kq.sort_values("rank_final")

    def _loai_top_1_pct(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Loại top 1% mô hình tải cao trong mỗi task."""
        ty_le =self.tham_so["ty_le_loai_outlier"]
        
        data = df.dropna(subset=["downloads"]).sort_values(
            ["downloads", "id"], ascending=[False, True]
        ).copy()

        thu_tu = data.groupby("task").cumcount()

        kich_thuoc = (
            data.groupby("task")["downloads"]
            .transform("size")
        )

        so_loai = np.minimum(
            np.ceil(kich_thuoc * ty_le).astype(int), kich_thuoc - 1
        )

        return data.loc[
            thu_tu >= so_loai
        ].copy()

    def _tong_hop_bai_bao(
    self,
    df_paper: pd.DataFrame,
    nhom: str
    ) -> pd.DataFrame:
        """Tổng hợp số bài báo và trung vị trích dẫn."""

        data = (
            df_paper
            .dropna(subset=["work_id"])
            .drop_duplicates(
                subset=[nhom, "work_id"]
            )
        )

        return (
            data.groupby(nhom)
            .agg(
                so_bai_bao=("work_id", "nunique"),
                median_cited_by_count=(
                    "cited_by_count", "median"
                ),
                    n_co_trich_dan=(
                    "cited_by_count", "count"
                )
            )
            .reset_index()
        )
    @staticmethod
    def _top_task(
        df: pd.DataFrame,
        n: int = 15
    ) -> list[str]:
        """Lấy n tác vụ có nhiều mô hình nhất."""

        return (
            df["task"]
            .value_counts()
            .head(n)
            .index
        .tolist()
    )
    
    def chay(
        self,
        models_clean: pd.DataFrame,
        paper_task_clean: pd.DataFrame,
        papers_clean: pd.DataFrame,
        models_linkage: pd.DataFrame | None = None,
        *,
        thu_muc_ra: str | Path | None = None,
        luu_ket_qua: bool = True,
        alpha: object = None,
    ) -> dict[str, pd.DataFrame]:
        """Phân tích ba bảng sạch; không chạy lại bước nạp hay làm sạch."""
        self.ghi_buoc("Bắt đầu phân tích EDA — Phần B.")
        top_n = int(self.tham_so["top_n_nhom"])
        n_min = int(self.tham_so["so_model_toi_thieu"])
        cot_id = "id"
        thu_muc_ra = Path(thu_muc_ra if thu_muc_ra is not None else self.cau_hinh.duong_dan["bang"])
        df = models_clean
        df_paper = paper_task_clean
        papers = papers_clean
        df_dl = df.loc[df["in_downloads_sample"].eq(True).fillna(False)]
        df_like = df.loc[df["in_likes_sample"].eq(True).fillna(False)]
        # papers_clean.id tương ứng paper_task_clean.paper_id.
        df_paper = df_paper.drop(
            columns="cited_by_count",
            errors="ignore"
        ).merge(
            papers[["work_id", "cited_by_count"]],
                on="work_id",
                how="left",
                validate="many_to_one"
            )
        ket_qua: dict[str, pd.DataFrame] = {}

        # ==========================================
        # CÂU 1: SỰ THAY ĐỔI CƠ CẤU TÁC VỤ
        # ==========================================

        self.ghi_buoc("Phân tích Câu 1.")

        top15 = self._top_task(df, self.tham_so["top_task"])

        bang_group = self.ty_trong_theo_nam(df)

        bang_task = self._co_cau_thoi_gian(
            df, "task", "year"
        )

        ket_qua[
            "cau1_ty_trong_task_group_theo_nam"
        ] = bang_group

        ket_qua[
            "cau1_ty_trong_top15_task_theo_nam"
        ] = bang_task[
            bang_task["task"].isin(top15)
        ].copy()

        bien_dong = self._bien_dong_ty_trong(
            bang_task, "task"
        )

        ket_qua[
            "cau1_bien_dong_ty_trong"
        ] = bien_dong

        ket_qua[
            "cau1_kiem_tra_do_nhay"
        ] = self._kiem_tra_do_nhay(
            df, df_dl, df_like
        )

        # Xu hướng theo quý
        bang_quy = self._co_cau_thoi_gian(
            df, "task", "quarter"
        )

        top5_task = self._top_task(df, 5)

        ket_qua[
            "cau1_ty_trong_theo_quy"
        ] = bang_quy[
            bang_quy["task"].isin(top5_task)
        ]

        # ==========================================
        # CÂU 2: DOWNLOADS VS LIKES
        # ==========================================

        self.ghi_buoc("Phân tích Câu 2.")

        top_dl, top_like = self._chon_top_n(
            df_dl, df_like, top_n
        )

        ket_qua[
            "cau2_so_sanh_task_group"
        ] = self.so_sanh_hai_nhom(
            top_dl, top_like
        )

        bang_so_sanh_task = self._so_sanh_co_cau(
            top_dl, top_like, "task"
        )

        ket_qua[
            "cau2_so_sanh_top15_task"
        ] = bang_so_sanh_task[
            bang_so_sanh_task["task"].isin(top15)
        ]

        ket_qua[
            "cau2_chong_lan_jaccard"
        ] = self._do_chong_lan(
            top_dl, top_like, cot_id
        )

        tach_biet = self._so_sanh_tach_biet(
            top_dl, top_like, cot_id
        )

        tach_biet["loai_phan_tich"] = "exclusive"

        theo_nam = self._so_sanh_theo_nam(
            top_dl, top_like
        )

        theo_nam["loai_phan_tich"] = "year"

        ket_qua[
            "cau2_phan_tich_tach_biet_va_theo_nam"
        ] = pd.concat(
            [tach_biet, theo_nam],
            ignore_index=True
        )

        ket_qua[
            "cau2_tuong_quan_spearman"
        ] = self._tuong_quan_spearman(df)

        # Kiểm tra độ nhạy theo cỡ mẫu
        cac_bang = []

        top_n_nhay = int(
          self.tham_so["top_n_nhay"]
        )

        for n in sorted({top_n, top_n_nhay}):
            dl, like = self._chon_top_n(
                df_dl, df_like, n
            )

            bang = self._so_sanh_co_cau(
                dl, like, "task_group"
            )

            bang["sample"] = f"Top {n}"
            cac_bang.append(bang)

        bang_full = self._so_sanh_co_cau(
            df_dl, df_like, "task_group"
        )

        bang_full["sample"] = "Full"  # Hai tập gốc không cùng cỡ mẫu.

        cac_bang.append(bang_full)

        ket_qua[
            "cau2_kiem_tra_do_nhay"
        ] = pd.concat(
            cac_bang,
            ignore_index=True
        )

        # ==========================================
        # CÂU 3: TÁC VỤ SỬ DỤNG NỔI BẬT
        # ==========================================

        self.ghi_buoc("Phân tích Câu 3.")

        cac_bang = []

        for ten, data in {
            "models_clean": df,
            "models_top_downloads": df_dl,
            "models_top_likes": df_like
        }.items():

            for nhom in ["task", "task_group"]:
                bang = self._thong_ke_mo_ta(
                    data, nhom
                )

                bang["dataset"] = ten
                bang["cap_do"] = nhom

                cac_bang.append(
                    bang.rename(
                        columns={nhom: "nhan"}
                    )
                )

        ket_qua[
            "cau3_trung_vi_luot_tai_3tap"
        ] = pd.concat(
            cac_bang,
            ignore_index=True
        )

        # Tổng hợp ba proxy
        bang_proxy = self.trung_vi_va_toc_do_tang(
            df
        )

        # Ghép nguồn OpenAlex theo task
        bai_bao = self._tong_hop_bai_bao(
            df_paper, "task"
        )

        bang_proxy = bang_proxy.merge(
            bai_bao,
            on="task",
            how="left",
            validate="one_to_one"
        )

        bang_proxy["so_bai_bao"] = (
            bang_proxy["so_bai_bao"]
            .fillna(0)
            .astype(int)
        )

        ket_qua[
            "cau3_proxy_toc_do_tang"
        ] = bang_proxy

        # Tổng hợp ở cấp task_group
        proxy_group = self._tong_hop_proxy(
            df, "task_group"
        )

        paper_group = self._tong_hop_bai_bao(
            df_paper, "task_group"
        )

        ket_qua[
            "cau3_proxy_task_group"
        ] = proxy_group.merge(
            paper_group,
            on="task_group",
            how="left", validate="one_to_one"
        )
        for bang in (bang_proxy, ket_qua["cau3_proxy_task_group"]):
            for cot in ("so_bai_bao", "n_co_trich_dan"):
                bang[cot] = bang[cot].fillna(0).astype(int)

        # Xếp hạng và kiểm tra độ bền
        rank_goc = self._xep_hang(
            bang_proxy, n_min
        )

        df_robust = self._loai_top_1_pct(df)

        proxy_robust = (
            self.trung_vi_va_toc_do_tang(
                df_robust
            )
        )

        rank_robust = self._xep_hang(
            proxy_robust.loc[proxy_robust["task"].isin(rank_goc["task"])], n_min
        )

        bang_rank = rank_goc.merge(
            rank_robust[
                ["task", "rank_final"]
            ].rename(
                columns={
                    "rank_final": "rank_sau_loai"
                }
            ),
            on="task",
            how="left"
        )

        bang_rank["delta_rank"] = (
            bang_rank["rank_sau_loai"]
            - bang_rank["rank_final"]
        )

        ket_qua[
            "cau3_xep_hang_va_do_ben"
        ] = bang_rank

        # ==========================================
        # CÂU 4: LIÊN KẾT NGHIÊN CỨU
        # ==========================================

        self.ghi_buoc("Phân tích Câu 4.")
        ket_qua[
            "cau4_thong_ke_lien_ket_nghien_cuu"
        ] = self.thong_ke_lien_ket_nghien_cuu(
            models_linkage if models_linkage is not None else df
        )
        ket_qua[
            "cau4_kiem_dinh_mann_whitney"
        ] = self.kiem_dinh_lien_ket_nghien_cuu(
            models_linkage if models_linkage is not None else df,
            alpha=alpha,
        )

        # ==========================================
        # XUẤT KẾT QUẢ CSV
        # ==========================================

        if luu_ket_qua:
            thu_muc_ra.mkdir(parents=True, exist_ok=True)
            for ten, bang in ket_qua.items():
                file_ra = thu_muc_ra / f"{ten}.csv"
                bang.to_csv(file_ra, index=False, encoding="utf-8-sig")
                self.ghi_buoc("Đã xuất bảng", f"{file_ra.name} — {len(bang)} dòng")

        self.logger.info(
            "Hoàn thành phân tích EDA."
        )

        return ket_qua
    
def tong_hop(
    df: pd.DataFrame,
    theo: list[str]
) -> pd.DataFrame:
    """Tổng hợp thống kê lượt tải theo các cột.

    Tham so:
        df: Bảng dữ liệu mô hình đã làm sạch.
        theo: Danh sách tên cột dùng để nhóm.

    Tra ve:
        Bảng tổng hợp thống kê mô tả theo từng nhóm.

    Ngoai le:
        DuLieuKhongHopLeError: Khi df không phải DataFrame hoặc danh sách cột nhóm rỗng.
        BangRongError: Khi bảng dữ liệu không có dòng.
        ThieuCotError: Khi thiếu cột trong `theo` hoặc thiếu `downloads`/`likes`.
    """
    if not isinstance(df, pd.DataFrame):
        raise DuLieuKhongHopLeError("Đầu vào phải là DataFrame.")
    if df.empty:
        raise BangRongError("Bảng dữ liệu đầu vào rỗng.")
    if not theo:
        raise DuLieuKhongHopLeError("Danh sách cột nhóm `theo` không được rỗng.")
    cot_bat_buoc = [*theo, "downloads", "likes"]
    thieu = [cot for cot in cot_bat_buoc if cot not in df.columns]
    if thieu:
        raise ThieuCotError(f"Thiếu cột bắt buộc: {sorted(set(thieu))}")

    return (
        df.groupby(theo)
        .agg(
            so_model=("downloads", "size"),
            tong_downloads=("downloads", "sum"),
            trung_vi_downloads=("downloads", "median"),
            trung_binh_downloads=("downloads", "mean"),
            tong_likes=("likes", "sum"),
            trung_vi_likes=("likes", "median")
        )
        .reset_index()
    )


def tra_loi_cau_hoi(
    df: pd.DataFrame
) -> dict[str, object]:
    """Trả về số liệu tóm tắt cho ba câu hỏi.

    Tham so:
        df: Bảng dữ liệu mô hình đã làm sạch.

    Tra ve:
        Từ điển số liệu tóm tắt cho Câu 1, Câu 2 và Câu 3.

    Ngoai le:
        DuLieuKhongHopLeError: Khi df không phải DataFrame.
        BangRongError: Khi bảng dữ liệu không có dòng.
        ThieuCotError: Khi thiếu cột bắt buộc để tính toán.
    """
    if not isinstance(df, pd.DataFrame):
        raise DuLieuKhongHopLeError("Đầu vào phải là DataFrame.")
    if df.empty:
        raise BangRongError("Bảng dữ liệu đầu vào rỗng.")
    cot_bat_buoc = ["task_group", "year", "task", "downloads", "likes"]
    thieu = [cot for cot in cot_bat_buoc if cot not in df.columns]
    if thieu:
        raise ThieuCotError(f"Thiếu cột bắt buộc: {sorted(thieu)}")

    co_cau = pd.crosstab(
        df["task_group"],
        df["year"],
        normalize="columns"
    ) * 100

    if co_cau.empty:
        raise BangRongError("Không có dữ liệu hợp lệ theo task_group và year.")

    bien_dong = (
        co_cau.iloc[:, -1]
        - co_cau.iloc[:, 0]
    )

    trung_vi = (
        df.groupby("task")["downloads"]
        .median()
        .sort_values(ascending=False)
    )

    return {
        "cau1": {
            "so_model": int(len(df)),
            "so_task": int(df["task"].nunique()),
            "nhom_tang_manh_nhat": (
                str(bien_dong.idxmax())
            ),
            "bien_dong_pp": float(
                bien_dong.max()
            )
        },
        "cau2": {
            "spearman_downloads_likes": float(
                df[["downloads", "likes"]].dropna().rank().corr().loc["downloads", "likes"]
            )
        },
        "cau3": {
            "task_median_downloads_cao_nhat": (
                str(trung_vi.idxmax())
            ),
            "median_downloads": float(
                trung_vi.max()
            )
        }
    }