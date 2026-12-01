# Yêu cầu Phân tích Khám phá Dữ liệu (EDA)

**Tên đề tài:** *Sự thay đổi về loại tác vụ và mức độ phổ biến của các mô hình AI mã nguồn mở trên Hugging Face giai đoạn 2022 – 2026*

**Mục đích tài liệu:** Xác định rõ các bảng số liệu, kiểm định thống kê, biểu đồ, mã nguồn và tiêu chí nghiệm thu mà phần EDA (`phan_tich.py` và `bieu_do.py`) cần thực hiện để trả lời trọn vẹn 3 câu hỏi nghiên cứu của đồ án.

---

## 1. Dữ liệu đầu vào (đã làm sạch) & Tham số cấu hình

Toàn bộ đường dẫn và tham số **bắt buộc đọc từ `cau_hinh.yaml`** (không ghi cứng trong mã nguồn).

### 1.1. Các tệp dữ liệu sạch (`data/processed/`)

| Tệp Parquet | Số dòng | Vai trò trong EDA |
| :--- | ---: | :--- |
| `models_clean.parquet` | 55.736 | **Dataset 1 (bảng chính)** — hợp nhất mẫu `likes` + `downloads` (giai đoạn `2022-03-02` → `2026-10-31`, 0 trùng ID). Phân bố theo năm: `2022`: 4.817, `2023`: 9.290, `2024`: 12.495, `2025`: 13.091, `2026`: 16.043. |
| `models_top_likes.parquet` | 50.000 | Tập con thuộc nhóm **được yêu thích** (`in_likes_sample == True`). |
| `models_top_downloads.parquet` | 15.000 | **Dataset 1b** — tập con thuộc nhóm **được tải nhiều** (`in_downloads_sample == True`). Chồng lấn với nhóm `likes`: **9.264 mô hình**. |
| `papers_clean.parquet` & `paper_task_clean.parquet` | 6.114 / 18.747 | Nguồn bổ trợ (tùy chọn mở rộng liên kết học thuật, không bắt buộc cho Câu 1–3). |

### 1.2. Các cột trọng tâm đã có sẵn trong `models_clean.parquet`
- **Thời gian:** `created`, `year` (`2022–2026`), `quarter` (`2022Q1–2026Q4`), `age_months` (`>= 0`, tính đến cuối ngày `2026-10-31`).
- **Tác vụ:** `task` (58 giá trị gồm 57 tác vụ chuẩn + `no_pipeline_tag`), `task_group` (7 nhóm: `NLP`, `Computer Vision`, `Generative Visual`, `Audio / Speech`, `Multimodal`, `Other`, `Unknown`), `task_source`.
- **Phổ biến & Sử dụng:**
  - `downloads`: **lượt tải 30 ngày gần nhất** tại thời điểm thu thập (dùng cho mức sử dụng hiện tại & proxy B1/B3).
  - `downloads_all`: **tổng lượt tải tích lũy cả đời** (`downloadsAllTime`, dùng cho proxy B2).
  - `downloads_per_month`: tốc độ tích lũy `downloads_all / age_months` (đã gán `NaN` cho `2.733` mô hình có `age_months < 1`).
  - `likes`, `log_downloads`, `log_downloads_all`, `log_likes`, `likes_per_1k_downloads`.
- **Cờ chọn mẫu:** `in_likes_sample`, `in_downloads_sample`.

### 1.3. Tham số chuẩn từ `cau_hinh.yaml`
- `ngay_bat_dau`: `"2022-01-01"` | `ngay_khoa_so`: `"2026-10-31"`
- `top_n_nhom`: `10000` (cỡ mẫu bằng nhau khi so sánh hai nhóm ở Câu 2)
- `so_model_toi_thieu`: `30` (ngưỡng lọc tác vụ quá nhỏ khi tính trung vị & tốc độ tăng ở Câu 3)
- `nguong_nhan_hiem`: `0.005` (`0,5%`, chỉ gom vào `Other` ở mức hiển thị biểu đồ)

---

## 2. Quy ước chung bắt buộc cho toàn bộ EDA

1. **Phân tích song song 2 cấp độ:** Luôn làm ở cả mức tổng quan (`task_group`) và chi tiết (`task` — top 10–15 tác vụ phổ biến nhất).
2. **Xử lý `no_pipeline_tag` (`Unknown`):** Chiếm **20,43%** (`11.388` mô hình sau khi đã khôi phục 4.071 mô hình từ `tags`). Phải **hiển thị riêng**, không gộp vào `Other` và không xóa âm thầm.
3. **So sánh theo năm luôn dùng tỷ trọng (`%`):** Vì năm 2026 chỉ có dữ liệu đến `31/10/2026` và kích thước mẫu từng năm khác nhau; mọi trục/chú thích năm 2026 phải ghi rõ `2026 (đến 10/2026)`.
4. **Chuẩn trực quan hóa (`ket_qua/hinh/*.png`):** Mọi biểu đồ phải có tiêu đề nêu thông điệp chính, nhãn trục kèm đơn vị, chú thích cỡ mẫu (`n=...`), font tiếng Việt rõ nét (DPI ≥ 150), dùng thang log khi vẽ phân phối `downloads`/`likes`.
5. **Trung thực với dữ liệu & nêu rõ giới hạn chọn mẫu (Selection Bias):**
   - Không áp đặt giả thuyết (ví dụ chỉ kết luận "tạo ảnh tăng" hay "tác vụ X được tải nhiều hơn like" khi số liệu thực tế chứng minh).
   - Mọi kết luận phải kèm 1 câu lưu ý rằng dữ liệu là **mẫu các mô hình nổi bật** (top 50k likes + top 15k downloads), không đại diện cho toàn bộ Hugging Face Hub.

---

## 3. Yêu cầu chi tiết theo từng Câu hỏi thành phần

### Câu 1: Tỷ trọng các loại tác vụ dịch chuyển thế nào qua các năm (2022 – 2026)?

- **Dữ liệu:** `models_clean.parquet` (bảng chính); kiểm tra độ nhạy trên `models_top_likes.parquet` và `models_top_downloads.parquet`.
- **Module triển khai:** `PhanTichTacVu.ty_trong_theo_nam()` & `VeBieuDoTacVu.ve_ty_trong_theo_nam()`.

#### Nội dung phân tích bắt buộc
1. **Bảng cơ cấu theo năm:** Pivot số lượng mô hình và tỷ trọng (`%` trong từng năm) cho:
   - Toàn bộ 7 nhóm `task_group × year`.
   - Top 15 `task × year`.
2. **Đo lường mức dịch chuyển (điểm phần trăm — pp):**
   - Tính biến động tỷ trọng từ `2022 → 2026` và chênh lệch giữa từng cặp năm liền kề (`2022→2023`, `2023→2024`, `2024→2025`, `2025→2026`).
   - Liệt kê rõ **Top 5 tác vụ tăng mạnh nhất** và **Top 5 tác vụ giảm mạnh nhất** (ví dụ kiểm chứng sự dịch chuyển giữa nhóm NLP truyền thống, `text-generation`, `Generative Visual`, `Multimodal`...).
3. **Xu hướng theo quý (`quarter`):** Trích chuỗi tỷ trọng theo quý cho 3–5 tác vụ tiêu biểu nhằm xác định thời điểm bùng nổ hoặc chững lại.
4. **Kiểm tra độ nhạy (Sensitivity Check — bắt buộc):** Lặp lại bảng tỷ trọng `task_group × year` trên 3 tập: (a) `models_clean`, (b) `models_top_likes`, (c) `models_top_downloads`. So sánh xem xu hướng có nhất quán hay bị lệch do cơ chế chọn mẫu.
5. **Kiểm định thống kê:** Chi-square độc lập giữa `task_group` và `year` kèm **Cramér's V** để lượng hóa độ lớn của sự dịch chuyển cơ cấu.

#### Đầu ra cần có cho Câu 1
- **Bảng (`ket_qua/bang/`):**
  - `cau1_ty_trong_task_group_theo_nam.csv`
  - `cau1_ty_trong_top15_task_theo_nam.csv`
  - `cau1_bien_dong_ty_trong.csv` (top tăng/giảm điểm `%`)
  - `cau1_kiem_tra_do_nhay.csv`
- **Biểu đồ (`ket_qua/hinh/`):**
  - `cau1_stacked_bar_task_group.png` — Stacked bar 100% theo năm cho `task_group`.
  - `cau1_line_top10_task.png` — Line chart tỷ trọng (%) theo năm cho top-10 `task`.
  - *(Khuyến nghị)* `cau1_xu_huong_theo_quy.png` — Line chart theo quý cho 3–5 tác vụ nổi bật.
- **Kết luận cần trả lời:** (i) Nhóm tác vụ nào chiếm ưu thế ở từng giai đoạn, (ii) Tác vụ nào nổi lên / suy giảm rõ nhất, (iii) Mốc thời gian chuyển dịch quan trọng.

---

### Câu 2: Cơ cấu tác vụ của nhóm mô hình được tải nhiều có khác nhóm mô hình được yêu thích không?

- **Dữ liệu:** `models_top_downloads.parquet` (Dataset 1b) và `models_top_likes.parquet` (Dataset 1).
- **Module triển khai:** `PhanTichTacVu.so_sanh_hai_nhom()` & `VeBieuDoTacVu.ve_so_sanh_nhom()`.

#### Nội dung phân tích bắt buộc
1. **Định nghĩa hai nhóm công bằng cùng cỡ mẫu:**
   - Chọn **Top `N = 10.000`** mô hình theo `downloads` (từ `models_top_downloads`) và **Top `N = 10.000`** mô hình theo `likes` (từ `models_top_likes`), lấy `N` từ `cau_hinh.yaml` (`top_n_nhom`).
   - Thử thêm ngưỡng `N = 5.000` (và toàn bộ hai tập `15.000` vs `50.000`) để kiểm tra độ ổn định của kết luận.
2. **Đo mức độ chồng lấn:** Đếm số mô hình xuất hiện ở cả hai nhóm và tính **chỉ số Jaccard** ($|A \cap B| / |A \cup B|$).
3. **So sánh cơ cấu tác vụ giữa hai nhóm:**
   - Tính cho cả `task_group` và top-15 `task`: `downloads_share (%)`, `likes_share (%)`, **chênh lệch (điểm %)** = `downloads_share - likes_share`, và **tỷ số tỷ trọng** (`downloads_share / likes_share`).
4. **Phân tích nhóm tách biệt (Exclusive Sets):** Loại bỏ phần chồng lấn để so sánh trực tiếp nhóm *chỉ có ở Top Downloads* vs *chỉ có ở Top Likes*, làm rõ sự khác biệt thuần túy giữa "được cộng đồng bấm thích" và "được triển khai/tải thực tế".
5. **Kiểm soát yếu tố thời gian:** So sánh tỷ trọng hai nhóm trong **cùng từng năm tạo mô hình (`year`)** để kiểm tra liệu sự khác biệt có còn tồn tại sau khi loại bỏ nhiễu "mô hình cũ tích lũy được nhiều like hơn" hay không.
6. **Kiểm định thống kê:**
   - Chi-square độc lập giữa biến nhóm (`downloads` vs `likes`) và `task_group` kèm **Cramér's V**.
   - Khoảng tin cậy **Bootstrap 95%** cho chênh lệch tỷ trọng của các tác vụ có độ lệch lớn nhất.

#### Đầu ra cần có cho Câu 2
- **Bảng (`ket_qua/bang/`):**
  - `cau2_so_sanh_task_group.csv`
  - `cau2_so_sanh_top15_task.csv`
  - `cau2_phan_tich_tach_biet_va_theo_nam.csv`
- **Biểu đồ (`ket_qua/hinh/`):**
  - `cau2_grouped_bar_task_group.png` — Grouped bar so sánh tỷ trọng 2 nhóm theo `task_group`.
  - `cau2_chenh_lech_top15_task.png` — Biểu đồ thanh phân kỳ (diverging bar) thể hiện tác vụ nghiêng về `downloads` vs nghiêng về `likes` (kèm khoảng tin cậy bootstrap).
- **Kết luận cần trả lời:** Hai nhóm có khác nhau có ý nghĩa thống kê không (kèm Cramér's V), tác vụ nào nghiêng mạnh về lượt tải (thực dụng/hạ tầng) và tác vụ nào nghiêng mạnh về lượt thích (thu hút chú ý/sáng tạo).

---

### Câu 3: Những loại tác vụ nào có mức độ sử dụng nổi bật?

- **Dữ liệu:** `models_clean.parquet`, `models_top_downloads.parquet`, `models_top_likes.parquet`.
- **Module triển khai:** `PhanTichTacVu.trung_vi_va_toc_do_tang()` & `VeBieuDoTacVu.ve_ma_tran_noi_bat()`.
- **Ngưỡng lọc:** Chỉ xếp hạng các tác vụ có `n >= 30` (`so_model_toi_thieu` trong `cau_hinh.yaml`), gắn cờ hoặc ghi chú riêng các tác vụ nhỏ hơn.

> **Lưu ý phương pháp luận bắt buộc về "tốc độ tăng":**
> Dữ liệu thu thập là **ảnh chụp tại một thời điểm (snapshot)**, không có chuỗi thời gian lượt tải theo từng tháng. Vì vậy, mọi chỉ số "tốc độ tăng" đều là **chỉ số thay thế (proxy)** và phải diễn giải đúng bản chất. Nhờ dữ liệu đã có cả `downloads` (30 ngày) và `downloads_all` (cả đời), phần này khai thác đủ cả 3 proxy B1, B2, B3.

#### Phần 3A — Trung vị lượt tải theo tác vụ
1. Tính **median**, **Q1 (P25)**, **Q3 (P75)**, **IQR** và **cỡ mẫu `n`** của cả `downloads` (30 ngày) và `downloads_all` (cả đời) cho từng `task_group` và top-15 `task`.
2. **Độ nhạy trên 3 tập dữ liệu:** Đặt song song bảng trung vị trên (a) `models_clean`, (b) `models_top_downloads`, (c) `models_top_likes`. *(Lưu ý: chỉ so thứ hạng giữa các tác vụ trong cùng một tập, không lấy median của tập top downloads để suy cho toàn Hub).*
3. **Kiểm định thống kê:**
   - **Kruskal–Wallis** (do phân phối lượt tải lệch phải mạnh, không dùng ANOVA) kèm cỡ hiệu ứng ($\epsilon^2$).
   - **Hậu kiểm Dunn** (hiệu chỉnh Holm hoặc Bonferroni) cho các cặp tác vụ chính.

#### Phần 3B — Tốc độ tăng lượt tải (Proxy)

| Proxy | Công thức tính | Ý nghĩa diễn giải chính xác |
| :--- | :--- | :--- |
| **B1. Mức dùng theo thế hệ (Cohort 30 ngày)** | Median `downloads` theo `task × year`; tính `%` thay đổi từng năm và **CAGR `2022 → 2025`** *(nêu riêng 2026 vì chưa đủ năm)* | Thế hệ mô hình mới của tác vụ này hiện có mức sử dụng cao hơn thế hệ cũ không |
| **B2. Tốc độ tích lũy theo tuổi (All-time)** | Median `downloads_per_month` (`downloads_all / age_months`, đã tự động loại mô hình `age_months < 1`) theo từng `task` | Tốc độ tích lũy lượt tải trung bình mỗi tháng kể từ khi phát hành |
| **B3. Dịch chuyển thị phần lượt tải** | `%` tổng `downloads` của từng `task` trong mỗi cohort năm tạo mô hình; tính biến động điểm `%` | Tác vụ đang mở rộng hay thu hẹp tỷ phần trong "chiếc bánh" lượt tải |

#### Phần 3C — Xác định "tác vụ nổi bật" & Kiểm tra độ bền (Robustness)
1. **Ma trận 2 trục (Quadrant Analysis):**
   - Trục X: `log10(median downloads)` (hoặc `median log_downloads`) — quy mô sử dụng.
   - Trục Y: Tốc độ tăng (chọn **B2: median `downloads_per_month`** làm trục chính, đối chiếu với **B1: CAGR 2022→2025**).
   - Kích thước điểm = số mô hình (`n`), màu sắc = `task_group`, kẻ 2 đường trung vị chia 4 góc phần tư:
     - **Cao – Tăng nhanh:** Tác vụ nổi bật nhất.
     - **Cao – Tăng chậm:** Tác vụ trưởng thành, ổn định.
     - **Thấp – Tăng nhanh:** Tác vụ mới nổi.
     - **Thấp – Tăng chậm:** Tác vụ ngách / suy giảm.
2. **Bảng xếp hạng tổng hợp:** Xếp hạng theo `median downloads` + xếp hạng theo tốc độ tăng → **hạng trung bình**; chỉ ra Top 5 tác vụ nổi bật nhất.
3. **Kiểm tra độ bền (Robustness Check):**
   - Loại bỏ **top 1% mô hình** có lượt tải cao nhất mỗi tác vụ xem thứ hạng Top 5 có thay đổi không.
   - Tính **chỉ số tập trung (`top5_model_share_%`)**: tỷ trọng lượt tải mà 5 mô hình đứng đầu chiếm trong mỗi tác vụ, nhằm phân biệt tác vụ *được dùng rộng rãi* với tác vụ *chỉ vài mô hình gánh toàn bộ lượt tải*.

#### Đầu ra cần có cho Câu 3
- **Bảng (`ket_qua/bang/`):**
  - `cau3_trung_vi_luot_tai_3tap.csv`
  - `cau3_proxy_toc_do_tang.csv` (tổng hợp B1, B2, B3 + `top5_model_share_%`)
  - `cau3_xep_hang_va_do_ben.csv`
- **Biểu đồ (`ket_qua/hinh/`):**
  - `cau3_boxplot_luot_tai_log.png` — Boxplot/Violin phân phối `log_downloads` theo top-15 `task`.
  - `cau3_slope_cohort_downloads.png` — Slope/Line chart median `downloads` theo năm (`2022 → 2025`) cho top-8 `task`.
  - `cau3_ma_tran_noi_bat.png` — Ma trận 4 góc phần tư (Quadrant Scatter).
- **Kết luận cần trả lời:** Tác vụ nào có trung vị lượt tải cao nhất/thấp nhất (có ý nghĩa thống kê hay không), tác vụ nào tăng tốc mạnh nhất theo proxy B1/B2/B3, và danh sách Top 5 tác vụ nổi bật vượt qua kiểm tra độ bền.

---

## 4. Yêu cầu tích hợp kỹ thuật & Kiểm thử

1. **Vị trí mã nguồn:**
   - Logic tính bảng & kiểm định đặt trong `src/tac_vu_hf/phan_tich.py` (`PhanTichTacVu`).
   - Logic vẽ và lưu PNG đặt trong `src/tac_vu_hf/bieu_do.py` (`VeBieuDoTacVu`).
   - Ghi các chỉ số thống kê chính (p-value, Cramér's V, Jaccard, Kruskal–Wallis H/p, Top 5 nổi bật) vào `ket_qua/tom_tat.json` khi chạy `python chay.py --buoc tat_ca`.
   - Notebook `notebooks/1.0-khao-sat-ban-dau.ipynb` chỉ dùng để khảo sát trực quan; toàn bộ bảng/hình chính thức phải tái lập được 100% qua `python chay.py --buoc tat_ca`.
2. **Kiểm thử tự động (`pytest`):**
   - Cập nhật `tests/test_phan_tich.py`: thay thế các `pytest.raises(NotImplementedError)` bằng kiểm tra đầu ra thực tế (đủ cột, tổng tỷ trọng mỗi năm xấp xỉ 100%, Jaccard ∈ [0, 1], không sinh `NaN`/`inf` sai quy định).
   - Cập nhật `tests/test_bieu_do.py`: kiểm tra hàm vẽ tạo ra tệp `.png` hợp lệ (kích thước > 0 byte) trong thư mục tạm `tmp_path`.

---

## 5. Checklist nghiệm thu phần EDA

- [ ] `python chay.py --buoc tat_ca` chạy thông suốt từ đầu đến cuối, không đường dẫn ghi cứng
- [ ] Đủ bảng `.csv` trong `ket_qua/bang/` cho cả Câu 1, Câu 2 và Câu 3
- [ ] Đủ biểu đồ `.png` trong `ket_qua/hinh/` (mỗi câu hỏi 2–3 biểu đồ rõ tiêu đề, đơn vị, `n=`, nhãn `2026 (đến 10/2026)`)
- [ ] Các chỉ số kiểm định (Chi-square, Cramér's V, Jaccard, Kruskal–Wallis, Dunn, Bootstrap CI) được lưu vào `ket_qua/tom_tat.json`
- [ ] Đã thực hiện đủ kiểm tra độ nhạy (3 tập dữ liệu ở Câu 1 & Câu 3; tách phần chồng lấn & kiểm soát theo năm ở Câu 2; loại top-1% & mức tập trung ở Câu 3)
- [ ] `no_pipeline_tag` (`Unknown`) được trình bày tách biệt, không gộp vào `Other`
- [ ] Có đoạn kết luận 3–5 dòng cho từng câu hỏi và mục **Hạn chế chung** (selection bias, snapshot proxy tốc độ tăng, năm 2026 chưa đủ 12 tháng, tỷ lệ thiếu `pipeline_tag` 20,43%)
- [ ] `PYTHONPATH=src pytest -v` vượt qua toàn bộ test trong `test_nap.py`, `test_lam_sach.py`, `test_phan_tich.py`, `test_bieu_do.py`
