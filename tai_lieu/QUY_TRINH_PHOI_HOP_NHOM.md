# Pipeline Quy trình Phối hợp Nhóm Từ Đầu Đến Cuối (A → Z)

**Tên đề tài:** *Sự thay đổi về loại tác vụ và mức độ phổ biến của các mô hình AI mã nguồn mở trên Hugging Face giai đoạn 2022 – 2026*  
**Môn học:** MTH10605 — Python cho Khoa học Dữ liệu

> Tài liệu này thiết kế **luồng công việc (Workflow Pipeline)** từ đầu tới cuối để **4 thành viên** có thể chia việc độc lập, làm song song không dẫm chân lên code của nhau, ghép nối mượt qua `chay.py`, và đảm bảo mỗi thành viên đều có đóng góp & số lượng Git commit rõ ràng trong `PHAN_CONG.md`.

---

## 1. Sơ đồ Luồng Tổng thể & Phụ thuộc Công việc

```mermaid
flowchart TD
    subgraph G1["Giai đoạn 1: Dữ liệu & Khung kho mã (ĐÃ XONG)"]
        T1["TV1: Crawl API (HF + OpenAlex)<br/>Đẩy lên HF Datasets + Viết nap.py, cau_hinh.yaml"]
    end

    subgraph G2["Giai đoạn 2: Làm sạch & Từ điển dữ liệu (ĐÃ XONG)"]
        T2["TV2: Viết lam_sach.py + task_mapping.csv<br/>Xuất data/processed/*.parquet + tu_dien_du_lieu.md"]
    end

    subgraph CONTRACT["Điểm chốt Hợp đồng Giao tiếp (Data Contract)"]
        C0["Chốt cứng tên bảng CSV & tên cột đầu ra<br/>của Câu 1, Câu 2, Câu 3 (xem Mục 3)"]
    end

    subgraph G3["Giai đoạn 3: Triển khai Phần B — CHẠY SONG SONG"]
        T3["TV3 (Nhánh feat/phan-tich):<br/>1. Khảo sát trên 1.0-khao-sat-ban-dau.ipynb<br/>2. Code phan_tich.py (Câu 1, 2, 3)<br/>3. Viết test_phan_tich.py"]
        T4["TV4 (Nhánh feat/bieu-do):<br/>1. Code bieu_do.py theo đúng tên cột đã chốt<br/>2. Viết test_bieu_do.py<br/>3. Dựng khung BAO_CAO & SLIDE"]
    end

    subgraph G4["Giai đoạn 4: Tích hợp Pipeline & Nghiệm thu Kỹ thuật"]
        INT["TV1 + TV3 + TV4:<br/>Nối vào chay.py (--buoc tat_ca)<br/>Xuất ket_qua/bang/*.csv, ket_qua/hinh/*.png, tom_tat.json<br/>Chạy pytest xanh toàn bộ"]
    end

    subgraph G5["Giai đoạn 5: Báo cáo, Slide & Đóng gói Nộp bài"]
        DOC["Cả 4 thành viên chia 4 phần viết BAO_CAO.pdf + SLIDE.pdf<br/>Cập nhật số commit thật vào PHAN_CONG.md & kiểm tra README.md"]
    end

    T1 --> T2 --> CONTRACT
    CONTRACT --> T3
    CONTRACT --> T4
    T3 --> INT
    T4 --> INT
    INT --> DOC
```

---

## 2. Phân công Trách nhiệm & Ranh giới File (Tránh Xung đột Git)

Nguyên tắc vàng: **Mỗi giai đoạn, mỗi thành viên làm chủ các file riêng biệt** để khi `git merge` không bao giờ đè code nhau.

| Thành viên | Vai trò chính | File được quyền sửa chính | Đầu ra bàn giao cho nhóm | Trạng thái hiện tại |
| :--- | :--- | :--- | :--- | :---: |
| **Thành viên 1**<br>*(Data & Pipeline Lead)* | Thu thập dữ liệu, quản lý cấu hình, ghép nối `chay.py` & quản lý nhánh `main` | `src/fetchers/`, `cau_hinh.yaml`, `src/tac_vu_hf/cau_hinh.py`, `src/tac_vu_hf/lop_co_so.py`, `src/tac_vu_hf/nap.py`, `tests/test_nap.py`, `chay.py`, `README.md` | 2 repo HF Datasets + bộ nạp `NapDuLieu` + pipeline tích hợp cuối | Phần thu thập & `nap.py` **Đã xong**; chờ tích hợp GĐ4 |
| **Thành viên 2**<br>*(Data Cleaning & QA)* | Làm sạch Dataset 1 & 2, chuẩn hóa nhãn tác vụ, kiểm thử chất lượng dữ liệu | `src/tac_vu_hf/lam_sach.py`, `data/external/task_mapping.csv`, `tests/test_lam_sach.py`, `tai_lieu/tu_dien_du_lieu.md` | 5 file Parquet sạch trong `data/processed/`, `nhat_ky.log`, từ điển dữ liệu | **Đã xong 100%** (sẵn sàng hỗ trợ review GĐ3–4) |
| **Thành viên 3**<br>*(EDA & Thống kê)* | Tính toán bảng tổng hợp, kiểm định thống kê & độ nhạy cho Câu 1, 2, 3 | `notebooks/1.0-khao-sat-ban-dau.ipynb`, `src/tac_vu_hf/phan_tich.py`, `tests/test_phan_tich.py` | Các bảng CSV chuẩn trong `ket_qua/bang/` + dict số liệu kiểm định cho `tom_tat.json` | **Đang chờ triển khai** |
| **Thành viên 4**<br>*(Visualization & Storytelling)* | Thiết kế biểu đồ chuẩn xuất bản, dẫn dắt bố cục Báo cáo & Slide | `src/tac_vu_hf/bieu_do.py`, `tests/test_bieu_do.py`, `tai_lieu/BAO_CAO.pdf`, `tai_lieu/SLIDE.pdf` | Các biểu đồ PNG (DPI ≥ 150) trong `ket_qua/hinh/` + Bản ghép Báo cáo & Slide | **Đang chờ triển khai** |

> **Gợi ý cân bằng khối lượng nếu Phần B nặng:** Vì Thành viên 1 và Thành viên 2 đã hoàn thành xong code Phần A, ở Giai đoạn 3–5 hai bạn có thể chia sẻ cùng TV3/TV4 theo từng câu hỏi (ví dụ: TV2 phụ kiểm tra độ nhạy & hậu kiểm thống kê Câu 3, TV1 phụ nối `tom_tat.json` và viết Chương 1–2 của Báo cáo).

---

## 3. Hợp đồng Dữ liệu Giữa TV3 (`phan_tich.py`) và TV4 (`bieu_do.py`)

Để **TV4 không phải ngồi chờ TV3 code xong mới vẽ được biểu đồ**, hai bạn thống nhất cứng **đầu ra của `PhanTichTacVu.chay()`** trả về một `dict[str, pd.DataFrame]` (đồng thời lưu ra `ket_qua/bang/<ten_khoa>.csv`) với tên khóa và tên cột cố định như sau:

| Câu hỏi | Khóa bảng / Tên file CSV (`ket_qua/bang/`) | Các cột bắt buộc phải có (TV3 xuất → TV4 đọc vẽ) | Biểu đồ tương ứng TV4 vẽ (`ket_qua/hinh/`) |
| :---: | :--- | :--- | :--- |
| **Câu 1** | `cau1_ty_trong_task_group_theo_nam` | `year`, `task_group`, `so_model`, `tong_nam`, `ty_trong_pct` | `cau1_stacked_bar_task_group.png` |
| **Câu 1** | `cau1_ty_trong_top15_task_theo_nam` | `year`, `task`, `task_group`, `so_model`, `tong_nam`, `ty_trong_pct` | `cau1_line_top10_task.png` |
| **Câu 1** | `cau1_bien_dong_ty_trong` | `task`, `task_group`, `tong_so_model`, `pct_2022`..`pct_2026`, `bien_dong_2022_2026_pp` | *(Bảng đưa vào Báo cáo)* |
| **Câu 1** | `cau1_xu_huong_theo_quy` | `quarter`, `task`, `so_model`, `tong_quy`, `ty_trong_pct` | `cau1_xu_huong_theo_quy.png` |
| **Câu 1** | `cau1_kiem_tra_do_nhay` | `tap_du_lieu`, `year`, `task_group`, `so_model`, `ty_trong_pct` | *(Bảng đối chiếu độ nhạy)* |
| **Câu 2** | `cau2_so_sanh_task_group` | `task_group`, `downloads_n`, `downloads_share_pct`, `likes_n`, `likes_share_pct`, `chenh_lech_pp`, `ty_so_ty_trong`, `ci_low_pp`, `ci_high_pp` | `cau2_grouped_bar_task_group.png` |
| **Câu 2** | `cau2_so_sanh_top15_task` | `task`, `downloads_n`, `downloads_share_pct`, `likes_n`, `likes_share_pct`, `chenh_lech_pp`, `ty_so_ty_trong`, `ci_low_pp`, `ci_high_pp` | `cau2_chenh_lech_top15_task.png` |
| **Câu 2** | `cau2_phan_tich_tach_biet_va_theo_nam` | `pham_vi`, `task_group`, `downloads_share_pct`, `likes_share_pct`, `chenh_lech_pp` | *(Bảng kiểm soát biến nhiễu)* |
| **Câu 3** | `cau3_trung_vi_luot_tai_3tap` | `tap_du_lieu`, `cap_do`, `nhan`, `n_model`, `median_dl_30d`, `q1_dl_30d`, `q3_dl_30d`, `median_dl_all` | `cau3_boxplot_luot_tai_log.png` *(kết hợp `models_clean`)* |
| **Câu 3** | `cau3_proxy_toc_do_tang` | `task`, `task_group`, `n_model`, `median_dl_30d`, `median_downloads_per_month`, `cohort_med_2022`..`cohort_med_2025`, `cagr_2022_2025_pct`, `bien_dong_thi_phan_dl_pp`, `top5_model_share_pct` | `cau3_slope_cohort_downloads.png` |
| **Câu 3** | `cau3_xep_hang_va_do_ben` | `task`, `task_group`, `n_model`, `median_dl_30d`, `median_downloads_per_month`, `rank_trung_binh`, `goc_phan_tu`, `rank_trung_binh_bo_top1pct`, `giu_vung_top5` | `cau3_ma_tran_noi_bat.png` |

> **Cách TV4 làm việc độc lập ngay hôm nay:** TV4 tạo DataFrame mẫu 5–10 dòng đúng các cột trên ngay trong `tests/test_bieu_do.py`, viết hàm vẽ chạy ra file `.png` trong `tmp_path` trước. Khi TV3 xong `phan_tich.py`, ghép vào là chạy ra biểu đồ thật ngay lập tức!

---

## 4. Lộ trình Thực hiện Từng Bước (Step-by-Step Checklist)

### Chặng 1 & Chặng 2: Nền tảng & Làm sạch Dữ liệu *(Đã hoàn tất)*
- [x] Khởi tạo cấu trúc kho mã chuẩn giảng viên yêu cầu (`cau_hinh.yaml`, `chay.py`, `src/tac_vu_hf/`, `tests/`).
- [x] Nạp dữ liệu thô (`nap.py`) và hoàn thiện `lam_sach.py` cho Dataset 1 (`55.736` models) & Dataset 2 (`6.114` papers).
- [x] Xuất 5 tệp Parquet sạch trong `data/processed/`, cập nhật `tu_dien_du_lieu.md` và vượt qua 10 unit test cơ sở.

---

### Chặng 3: Phân tích EDA & Trực quan hóa *(Thực hiện song song)*

#### Đầu việc của Thành viên 3 (nhánh `feat/phan-tich-eda`)
- [ ] **Bước 3.1 (Notebook khảo sát):** Chạy thử và bổ sung nhận xét nhanh trong `notebooks/1.0-khao-sat-ban-dau.ipynb` *(commit 1)*.
- [ ] **Bước 3.2 (Câu 1):** Cài đặt `PhanTichTacVu.ty_trong_theo_nam()` (pivot tỷ trọng, biến động điểm `%`, xu hướng quý, độ nhạy 3 tập, Chi-square + Cramér's V) + thêm test Câu 1 vào `tests/test_phan_tich.py` *(commit 2)*.
- [ ] **Bước 3.3 (Câu 2):** Cài đặt `PhanTichTacVu.so_sanh_hai_nhom()` (Top `N=10.000`, Jaccard, chênh lệch điểm `%`, Bootstrap CI 95%, tách phần chồng lấn & theo năm) + thêm test Câu 2 *(commit 3)*.
- [ ] **Bước 3.4 (Câu 3):** Cài đặt `PhanTichTacVu.trung_vi_va_toc_do_tang()` (trung vị 3 tập, Kruskal–Wallis + hậu kiểm Dunn, proxy B1/B2/B3, ma trận 4 góc & độ bền bỏ top 1%) + hoàn thiện `chay()` xuất CSV + thêm test Câu 3 *(commit 4)*.

#### Đầu việc của Thành viên 4 (nhánh `feat/bieu-do`)
- [ ] **Bước 3.5 (Style dùng chung & Câu 1):** Thiết lập bảng màu cố định cho 7 `task_group`, nhãn `2026 (đến 10/2026)` và cài đặt `VeBieuDoTacVu.ve_ty_trong_theo_nam()` *(commit 1)*.
- [ ] **Bước 3.6 (Câu 2):** Cài đặt `VeBieuDoTacVu.ve_so_sanh_nhom()` (Grouped bar + Diverging bar có thanh sai số Bootstrap CI) *(commit 2)*.
- [ ] **Bước 3.7 (Câu 3 & Test biểu đồ):** Cài đặt `VeBieuDoTacVu.ve_ma_tran_noi_bat()` (Boxplot log, Slope cohort, Quadrant scatter) + cập nhật `tests/test_bieu_do.py` kiểm tra sinh file `.png` thật *(commit 3)*.

#### Điểm kiểm tra (Checkpoint Chặng 3)
- [ ] Nhánh của TV3 chạy `PYTHONPATH=src pytest tests/test_phan_tich.py -v` PASS 100%.
- [ ] Nhánh của TV4 chạy `PYTHONPATH=src pytest tests/test_bieu_do.py -v` PASS 100%.

---

### Chặng 4: Tích hợp Pipeline Đầu-Cuối & Kiểm thử Tổng thể

**Người thực hiện:** TV1 chủ trì ghép nhánh (`merge`) cùng TV2, TV3, TV4 kiểm tra chéo.

- [ ] **Bước 4.1:** Merge `feat/phan-tich-eda` và `feat/bieu-do` vào `main`.
- [ ] **Bước 4.2:** Cập nhật `src/tac_vu_hf/__init__.py` (xuất đủ lớp/hàm công khai) và nối `PhanTichTacVu` + `VeBieuDoTacVu` trong `chay.py` để ghi cả số liệu kiểm định EDA vào `ket_qua/tom_tat.json`.
- [ ] **Bước 4.3:** Chạy lệnh duy nhất từ đầu tới cuối:
  ```bash
  python chay.py --buoc tat_ca
  PYTHONPATH=src pytest -v
  ```
- [ ] **Bước 4.4 (Hội ý số liệu cả nhóm — 30 phút):** Cả 4 thành viên cùng mở `ket_qua/hinh/*.png`, `ket_qua/bang/*.csv` và `ket_qua/tom_tat.json` để chốt các con số chính đưa vào Báo cáo (tránh mỗi người trích một con số khác nhau).

---

### Chặng 5: Viết Báo cáo (`BAO_CAO.pdf`), Làm Slide (`SLIDE.pdf`) & Nộp bài

Để cả 4 thành viên cùng tham gia viết báo cáo nhanh và đồng bộ:

| Phần trong Báo cáo & Slide | Người viết chính | Nội dung cốt lõi cần trình bày |
| :--- | :--- | :--- |
| **Phần 1: Giới thiệu, Nguồn dữ liệu & Kiến trúc Pipeline** | **Thành viên 1** | Đặt vấn đề, câu hỏi nghiên cứu, cách thu thập 2 dataset HF + OpenAlex, kiến trúc module OOP & `cau_hinh.yaml`. |
| **Phần 2: Tiền xử lý, Làm sạch & Đánh giá Chất lượng Dữ liệu** | **Thành viên 2** | Quy trình bước 1.1 → 1.8 & A2, khôi phục 4.071 nhãn từ `tags`, xử lý xung đột mẫu, giải thích `downloads` (30 ngày) vs `downloadsAllTime`. |
| **Phần 3: Kết quả Phân tích & Kiểm định Thống kê (Câu 1, 2, 3)** | **Thành viên 3** | Trình bày bảng số liệu, kết quả Chi-square, Cramér's V, Jaccard, Kruskal–Wallis, Dunn, phân tích độ nhạy & độ bền. |
| **Phần 4: Trực quan hóa, Thảo luận, Hạn chế & Tổng hợp Slide** | **Thành viên 4** | Nhúng biểu đồ PNG kèm diễn giải câu chuyện, tổng kết **Hạn chế chung** (selection bias, proxy tốc độ tăng, năm 2026 đến T10, 20,4% `no_pipeline_tag`), xuất `tai_lieu/BAO_CAO.pdf` & `tai_lieu/SLIDE.pdf`. |

---

## 5. Quy tắc Git Chuẩn Để Cả Nhóm Có Điểm Commit Đẹp

Giảng viên yêu cầu ghi rõ **số commit của từng thành viên** trong `PHAN_CONG.md`. Cả nhóm thống nhất quy trình Git sau:

### 5.1. Quy trình làm việc trên nhánh riêng
```bash
# 1. Luôn kéo bản mới nhất từ main trước khi bắt đầu
git checkout main
git pull origin main

# 2. Tạo nhánh theo tên thành viên / tính năng
git checkout -b feat/tv3-phan-tich-eda   # hoặc feat/tv4-bieu-do

# 3. Chia nhỏ thành nhiều commit có ý nghĩa (mỗi bước xong test là commit ngay, KHÔNG dồn 1 cục cuối kỳ)
git add src/tac_vu_hf/phan_tich.py tests/test_phan_tich.py
git commit -m "feat(eda): implement Cau 1 yearly task share and chi-square test"

# 4. Đẩy nhánh lên GitHub và tạo Pull Request để thành viên khác review
git push -u origin feat/tv3-phan-tich-eda
```

### 5.2. Những thứ KHÔNG commit lên Git
- Không sửa hoặc commit đè dữ liệu thô trong `data/raw/` (đã được `.gitignore` chặn).
- Không commit thư mục môi trường `.venv/`, `__pycache__/`, `.DS_Store`.
- Mọi tham số mới nếu cần thêm phải khai báo vào `cau_hinh.yaml`, **tuyệt đối không hardcode đường dẫn** kiểu `/Users/ten_ban/...` trong code hay notebook.

### 5.3. Lệnh kiểm tra cuối cùng trước khi nộp bài
Trước giờ khóa sổ nộp đồ án, nhóm trưởng chạy 3 lệnh sau để nghiệm thu toàn bộ kho mã và điền số commit vào `PHAN_CONG.md`:

```bash
# 1. Thống kê chính xác số commit từng thành viên để điền vào PHAN_CONG.md
git shortlog -sn --no-merges

# 2. Chạy lại toàn bộ kiểm thử tự động
PYTHONPATH=src pytest -v

# 3. Chạy lại pipeline từ đầu tới cuối để đảm bảo tái lập 100%
python chay.py --buoc tat_ca
```
