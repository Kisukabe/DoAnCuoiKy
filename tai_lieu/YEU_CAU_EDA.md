# Yêu cầu Phân tích Khám phá Dữ liệu (EDA) & Trực quan hóa

**Tên đề tài:** *Sự thay đổi về loại tác vụ và mức độ phổ biến của các mô hình AI mã nguồn mở trên Hugging Face giai đoạn 2022 – 2026*  
**Môn học:** MTH10605 — Python cho Khoa học Dữ liệu  
**Phạm vi tài liệu:** Giao nhiệm vụ chi tiết cho thành viên phụ trách **Phần B — EDA (`phan_tich.py`, `bieu_do.py`, `notebooks/1.0-khao-sat-ban-dau.ipynb`, `test_phan_tich.py`, `test_bieu_do.py`)**, bám sát toàn bộ yêu cầu của đề bài `LT/DoAn_CuoiKy.pdf`.

---

## 1. Dữ liệu đầu vào (đã làm sạch — định dạng `.csv`) & Cấu hình

Toàn bộ đường dẫn và tham số **bắt buộc đọc từ `cau_hinh.yaml`** (không ghi cứng trong mã nguồn).

### 1.1. Các tệp `.csv` sạch trong `data/processed/`

| Tệp CSV (UTF-8) | Số dòng | Vai trò trong EDA |
| :--- | ---: | :--- |
| `models_clean.csv` | 55.736 | **Dataset 1 (bảng chính)** — hợp nhất mẫu `likes` + `downloads` (`2022-03-02` → `2026-10-31`, 0 trùng ID). Phân bố theo năm: `2022`: 4.817, `2023`: 9.290, `2024`: 12.495, `2025`: 13.091, `2026`: 16.043. |
| `models_top_likes.csv` | 50.000 | **Tập mẫu yêu thích** (`in_likes_sample == True`). |
| `models_top_downloads.csv` | 15.000 | **Dataset 1b — Tập mẫu tải nhiều** (`in_downloads_sample == True`). Chồng lấn với mẫu `likes`: **9.264 mô hình**. |
| `papers_clean.csv` & `paper_task_clean.csv` | 6.114 / 18.747 | **Nguồn thứ 2 (OpenAlex)** đã nối theo khóa `arxiv_id` — dùng để đối chiếu mức độ quan tâm học thuật (`cited_by_count`, số bài báo gắn với từng tác vụ), đảm bảo thỏa mãn **Điều kiện 1 (Hai nguồn dữ liệu)**. |

> **Cách đọc chuẩn trong Pandas:**
> ```python
> df_models = pd.read_csv(processed_dir / "models_clean.csv", parse_dates=["created"])
> df_likes = pd.read_csv(processed_dir / "models_top_likes.csv", parse_dates=["created"])
> df_downloads = pd.read_csv(processed_dir / "models_top_downloads.csv", parse_dates=["created"])
> df_paper_task = pd.read_csv(processed_dir / "paper_task_clean.csv", parse_dates=["publication_date"])
> ```

### 1.2. Các cột trọng tâm đã có sẵn trong `models_clean.csv`
- **Thời gian:** `created`, `year` (`2022–2026`), `quarter` (`2022Q1–2026Q4`), `age_months` (`>= 0`, tính đến `2026-10-31`).
- **Tác vụ:** `task` (58 giá trị gồm 57 tác vụ chuẩn + `no_pipeline_tag`), `task_group` (7 nhóm: `NLP`, `Computer Vision`, `Generative Visual`, `Audio / Speech`, `Multimodal`, `Other`, `Unknown`), `task_source`.
- **Mức độ phổ biến & sử dụng:**
  - `downloads`: **lượt tải 30 ngày gần nhất** tại thời điểm thu thập (dùng cho mức sử dụng hiện tại & proxy B1/B3).
  - `downloads_all`: **tổng lượt tải tích lũy cả đời** (`downloadsAllTime`, dùng cho proxy B2).
  - `downloads_per_month`: tốc độ tích lũy `downloads_all / age_months` (đã gán `NaN` cho `2.733` mô hình có `age_months < 1`).
  - `likes`, `log_downloads`, `log_downloads_all`, `log_likes`, `likes_per_1k_downloads`.
- **Cờ chọn mẫu:** `in_likes_sample`, `in_downloads_sample`.

### 1.3. Tham số chuẩn từ `cau_hinh.yaml`
- `ngay_bat_dau`: `"2022-01-01"` | `ngay_khoa_so`: `"2026-10-31"`
- `top_n_nhom`: `10000` (cỡ mẫu bằng nhau khi so sánh 2 nhóm ở Câu 2)
- `so_model_toi_thieu`: `30` (ngưỡng lọc tác vụ quá nhỏ khi xếp hạng ở Câu 3)
- `nguong_nhan_hiem`: `0.005` (`0,5%`, chỉ gom vào `Other` ở mức hiển thị biểu đồ)

---

## 2. Phạm vi & Quy ước bắt buộc (theo `DoAn_CuoiKy.pdf`)

> [!IMPORTANT]
> **Đúng phạm vi Mục 2.1 & 2.2 của `DoAn_CuoiKy.pdf`:**
> - **NẰM TRONG PHẠM VI (tính điểm):** `groupby`, bảng chéo (`pivot_table` / `crosstab`), chỉ số theo thời gian, tính toán vector hóa bằng **NumPy**, **thống kê mô tả** (tổng, trung bình, trung vị, phân vị Q1/Q3/IQR, độ lệch chuẩn, tỷ lệ `%`, tương quan, chỉ số tăng trưởng), trực quan hóa và diễn giải kết quả.
> - **NGOÀI PHẠM VI (KHÔNG tính điểm — không cần làm):** Huấn luyện mô hình ML dự báo/phân loại/gom cụm; suy luận thống kê (kiểm định giả thuyết Chi-square/Kruskal–Wallis/Dunn, khoảng tin cậy, bootstrap).

### Quy tắc trình bày & trực quan hóa bắt buộc
1. **Phân tích song song 2 cấp độ:** Luôn làm ở cả mức tổng quan (`task_group`) và chi tiết (`task` — top 10–15 tác vụ phổ biến nhất).
2. **Xử lý `no_pipeline_tag` (`Unknown`):** Chiếm **20,43%** (`11.388` mô hình). Phải **hiển thị tách biệt**, không gộp vào `Other` và không xóa âm thầm.
3. **So sánh theo năm luôn dùng tỷ trọng (`%`):** Vì năm 2026 chỉ có dữ liệu đến `31/10/2026` và cỡ mẫu từng năm khác nhau; mọi nhãn năm 2026 phải ghi rõ `2026 (đến 10/2026)`.
4. **Chuẩn biểu đồ (Mục 6.2 — tránh bị trừ điểm Tiêu chí 4):**
   - Xuất file `.png` vào `ket_qua/hinh/` với độ phân giải **≥ 150 dpi**, **KHÔNG gọi `plt.show()`** trong mã chạy chính.
   - Mọi biểu đồ bắt buộc có: **tiêu đề nêu thông điệp**, **nhãn trục kèm đơn vị**, **chú giải (legend)** và **cỡ mẫu (`n=...`)**.
   - **Cấm các lỗi trực quan hóa:** Không cắt trục số bắt đầu khác 0 mà không ghi rõ; **không vẽ biểu đồ tròn (pie chart) cho hơn 6 nhóm**; **không vẽ 2 trục tung khác đơn vị trên cùng một hình**.
5. **Trung thực với dữ liệu:** Các ví dụ bên dưới mỗi câu hỏi chỉ là **trực giác định hướng ban đầu**; kết luận cuối cùng phải dựa 100% trên con số thật từ dữ liệu và luôn nêu rõ giới hạn chọn mẫu (mẫu top 50k likes + top 15k downloads, không phải toàn bộ Hub).

---

## 3. Yêu cầu chi tiết theo 3 Câu hỏi thành phần

### Câu 1: Tỷ trọng các loại tác vụ dịch chuyển thế nào qua các năm (2022 – 2026)?

- **Ý tưởng / trực giác cần kiểm chứng:** Ví dụ hồi 2022 các mô hình AI hỗ trợ viết/xử lý văn bản chiếm tỷ lệ cao, nhưng các năm gần đây AI tạo hình ảnh (`Generative Visual`) hay đa phương thức (`Multimodal`) có tăng tỷ trọng mạnh hơn không?
- **Dữ liệu:** `models_clean.csv` (Dataset 1); kiểm tra độ nhạy trên `models_top_likes.csv` và `models_top_downloads.csv`.
- **Module triển khai:** `PhanTichTacVu.ty_trong_theo_nam()` & `VeBieuDoTacVu.ve_ty_trong_theo_nam()`.

#### Việc cần làm
1. **Bảng cơ cấu theo năm:** Dùng `groupby` / `pivot_table` tính số lượng mô hình và tỷ trọng (`%` trong từng năm) cho:
   - Toàn bộ 7 nhóm `task_group × year`.
   - Top 15 `task × year`.
2. **Đo mức độ dịch chuyển (điểm phần trăm — `pp`):**
   - Tính chênh lệch tỷ trọng `2022 → 2026` và biến động giữa từng cặp năm liền kề (`2022→2023`, `2023→2024`, `2024→2025`, `2025→2026`).
   - Xác định rõ **Top 5 tác vụ tăng tỷ trọng mạnh nhất** và **Top 5 tác vụ giảm tỷ trọng mạnh nhất**.
3. **Xu hướng theo quý (`quarter`):** Tính chuỗi tỷ trọng theo quý cho 3–5 tác vụ tiêu biểu để thấy rõ mốc thời điểm bùng nổ hoặc chững lại.
4. **Kiểm tra độ nhạy (Sensitivity Check):** Lặp lại bảng tỷ trọng `task_group × year` trên 3 tập (`models_clean`, `models_top_likes`, `models_top_downloads`) để kiểm chứng xu hướng có nhất quán giữa các mẫu hay không.

#### Đầu ra cho Câu 1
- **Bảng (`ket_qua/bang/`):**
  - `cau1_ty_trong_task_group_theo_nam.csv`
  - `cau1_ty_trong_top15_task_theo_nam.csv`
  - `cau1_bien_dong_ty_trong.csv`
  - `cau1_kiem_tra_do_nhay.csv`
- **Biểu đồ (`ket_qua/hinh/`):**
  - `cau1_stacked_bar_task_group.png` — Stacked bar 100% theo năm cho `task_group`.
  - `cau1_line_top10_task.png` — Line chart tỷ trọng (%) theo năm cho top-10 `task`.

---

### Câu 2: Cơ cấu tác vụ của nhóm mô hình được tải nhiều có khác nhóm mô hình được yêu thích không?

- **Ý tưởng / trực giác cần kiểm chứng:** Được bấm **like** khác với được **download** thực tế — ví dụ cộng đồng có thể thích bấm like các mô hình AI tạo ảnh đẹp/nổi tiếng, nhưng thực tế lại tải về chạy nhiều hơn các mô hình hỗ trợ viết/code/hạ tầng (`NLP`, `feature-extraction`, ...)?
- **Dữ liệu:** `models_top_downloads.csv` (Dataset 1b) và `models_top_likes.csv` (Dataset 1).
- **Module triển khai:** `PhanTichTacVu.so_sanh_hai_nhom()` & `VeBieuDoTacVu.ve_so_sanh_nhom()`.

#### Việc cần làm
1. **Lấy hai nhóm cùng cỡ mẫu công bằng:**
   - Chọn **Top `N = 10.000`** mô hình có `downloads` cao nhất (từ `models_top_downloads.csv`) và **Top `N = 10.000`** mô hình có `likes` cao nhất (từ `models_top_likes.csv`), đọc `N` từ `cau_hinh.yaml` (`top_n_nhom`).
   - Kiểm tra thêm với `N = 5.000` (và toàn bộ 2 tập `15.000` vs `50.000`) để xem kết luận có ổn định không.
2. **Đo mức độ chồng lấn:** Đếm số mô hình nằm trong cả 2 top-N và tính **chỉ số Jaccard** $= |A \cap B| / |A \cup B|$.
3. **So sánh cơ cấu tác vụ giữa 2 nhóm:**
   - Tính cho cả `task_group` và top-15 `task`: `downloads_share (%)`, `likes_share (%)`, **chênh lệch (điểm %)** `= downloads_share - likes_share`, và **tỷ số tỷ trọng** `downloads_share / likes_share`.
4. **Phân tích 2 tập tách biệt (Exclusive Sets):** Loại phần chồng lấn để so sánh trực tiếp nhóm *chỉ có ở Top Downloads* vs *chỉ có ở Top Likes*.
5. **Kiểm soát yếu tố thời gian (`year`):** So sánh tỷ trọng 2 nhóm trong cùng từng năm tạo mô hình để loại trừ nhiễu "mô hình ra mắt lâu tích lũy được nhiều like hơn".
6. **Tương quan mô tả:** Tính hệ số tương quan hạng Spearman giữa `downloads` và `likes` trên toàn tập và theo từng `task_group`.

#### Đầu ra cho Câu 2
- **Bảng (`ket_qua/bang/`):**
  - `cau2_so_sanh_task_group.csv`
  - `cau2_so_sanh_top15_task.csv`
  - `cau2_phan_tich_tach_biet_va_theo_nam.csv`
- **Biểu đồ (`ket_qua/hinh/`):**
  - `cau2_grouped_bar_task_group.png` — Grouped bar so sánh tỷ trọng (%) giữa nhóm Downloads và nhóm Likes theo `task_group`.
  - `cau2_chenh_lech_top15_task.png` — Biểu đồ thanh phân kỳ (diverging bar) thể hiện tác vụ nghiêng về `downloads` (+) vs nghiêng về `likes` (-).

---

### Câu 3: Những loại tác vụ nào có mức độ sử dụng nổi bật?

- **Ý tưởng / trực giác cần kiểm chứng:** Làm sao biết loại AI nào đang thực sự được sử dụng rộng rãi và tăng tốc mạnh nhất? Ta đo đồng thời **quy mô sử dụng (trung vị lượt tải)** và **tốc độ tăng lượt tải** theo từng loại tác vụ.
- **Dữ liệu:** `models_clean.csv`, `models_top_downloads.csv`, `models_top_likes.csv` + đối chiếu bổ trợ với **`paper_task_clean.csv`** (nguồn OpenAlex).
- **Module triển khai:** `PhanTichTacVu.trung_vi_va_toc_do_tang()` & `VeBieuDoTacVu.ve_ma_tran_noi_bat()`.
- **Ngưỡng lọc:** Chỉ xếp hạng các tác vụ có `n >= 30` (`so_model_toi_thieu` trong `cau_hinh.yaml`).

> **Lưu ý quan trọng về "tốc độ tăng":**  
> Dữ liệu thu thập là **ảnh chụp tại một thời điểm (snapshot)**, không có chuỗi lượt tải theo từng tháng. Vì vậy "tốc độ tăng" được đo qua **3 chỉ số thay thế (proxy)** từ `downloads` (30 ngày) và `downloads_all` (cả đời):

#### Phần 3A — Trung vị & phân phối lượt tải theo tác vụ
1. Tính thống kê mô tả bằng `groupby` + **NumPy**: **median**, **mean**, **std**, **Q1 (P25)**, **Q3 (P75)**, **IQR** và **cỡ mẫu `n`** của cả `downloads` (30 ngày) và `downloads_all` (cả đời) cho từng `task_group` và top-15 `task`.
2. Đặt song song bảng trung vị trên 3 tập (`models_clean`, `models_top_downloads`, `models_top_likes`) để kiểm tra độ nhạy thứ hạng.

#### Phần 3B — Tốc độ tăng lượt tải (3 Proxy)

| Proxy | Công thức tính | Ý nghĩa diễn giải |
| :--- | :--- | :--- |
| **B1. Mức dùng theo thế hệ (Cohort 30 ngày)** | Median `downloads` theo `task × year`; tính `%` thay đổi từng năm và **CAGR `2022 → 2025`** *(tách riêng 2026 vì chưa đủ năm)* | Thế hệ mô hình mới của tác vụ này hiện có mức sử dụng cao hơn thế hệ cũ không |
| **B2. Tốc độ tích lũy theo tuổi (All-time)** | Median `downloads_per_month` (`downloads_all / age_months`, đã tự loại `age_months < 1`) theo từng `task` | Tốc độ tích lũy lượt tải trung bình mỗi tháng kể từ lúc phát hành |
| **B3. Dịch chuyển thị phần lượt tải** | `%` tổng `downloads` của từng `task` trong mỗi cohort năm tạo mô hình; tính biến động điểm `%` | Tác vụ đang mở rộng hay thu hẹp thị phần lượt tải |

#### Phần 3C — Xác định "Tác vụ nổi bật", Kiểm tra độ bền & Đối chiếu nguồn 2 (OpenAlex)
1. **Ma trận 4 góc phần tư (Quadrant Analysis):**
   - Trục X: `median log_downloads` (hoặc `log10(median downloads)`) — quy mô sử dụng.
   - Trục Y: Tốc độ tăng (**B2: median `downloads_per_month`** làm trục chính, đối chiếu với **B1: CAGR `2022→2025`**).
   - Kẻ 2 đường trung vị chia 4 vùng: **Cao – Tăng nhanh (Nổi bật nhất)**, **Cao – Tăng chậm (Ổn định)**, **Thấp – Tăng nhanh (Mới nổi)**, **Thấp – Tăng chậm (Ngách)**.
2. **Xếp hạng tổng hợp & Kiểm tra độ bền (Robustness):**
   - Xếp hạng trung bình từ hạng `median downloads` + hạng tốc độ tăng → chỉ ra **Top 5 tác vụ nổi bật nhất**.
   - Loại bỏ **top 1% mô hình** tải cao nhất mỗi tác vụ xem Top 5 có thay đổi không.
   - Tính **tỷ trọng tập trung (`top5_model_share_%`)**: `%` tổng lượt tải do 5 mô hình đứng đầu chiếm trong mỗi tác vụ (để phân biệt tác vụ *dùng rộng rãi* vs *chỉ vài model gánh toàn bộ*).
3. **Liên kết nguồn thứ 2 (`paper_task_clean.csv` — bắt buộc theo Phụ lục Hai nguồn dữ liệu):**
   - Từ `paper_task_clean.csv`, tổng hợp theo `task_group` (và top `task`): **số bài báo arXiv liên kết** (`so_bai_bao`) và **trung vị lượt trích dẫn học thuật** (`median_cited_by_count`).
   - Ghép vào bảng tổng hợp Câu 3 để trả lời thêm: *Tác vụ được tải nhiều trong thực tế có đồng thời là tác vụ được trích dẫn nhiều trong học thuật không?*

#### Đầu ra cho Câu 3
- **Bảng (`ket_qua/bang/`):**
  - `cau3_trung_vi_luot_tai_3tap.csv`
  - `cau3_proxy_toc_do_tang.csv` (gồm B1, B2, B3, `top5_model_share_%`, và cột `so_bai_bao`, `median_cited_by_count` từ nguồn 2)
  - `cau3_xep_hang_va_do_ben.csv`
- **Biểu đồ (`ket_qua/hinh/`):**
  - `cau3_boxplot_luot_tai_log.png` — Boxplot phân phối `log_downloads` theo top-15 `task`.
  - `cau3_ma_tran_noi_bat.png` — Ma trận 4 góc phần tư (Quadrant Scatter).
  - *(Khuyến nghị)* `cau3_slope_cohort_downloads.png` — Line/Slope chart median `downloads` theo năm (`2022 → 2025`) cho top-8 `task`.

---

## 4. Yêu cầu Mã nguồn, Giao diện Công khai & Kiểm thử (`DoAn_CuoiKy.pdf`)

1. **Thiết kế lớp OOP (Mục 5.1):**
   - `PhanTichTacVu(LopCoSo)` trong `src/tac_vu_hf/phan_tich.py` và `VeBieuDoTacVu(LopCoSo)` trong `src/tac_vu_hf/bieu_do.py` kế thừa `LopCoSo` và cài đè `chay()`.
   - Mọi lớp, phương thức công khai đều có **chú thích kiểu (`type hints`)**, **docstring đúng khuôn (`Tham so / Tra ve / Ngoai le`)** và **comment tiếng Việt** dễ hiểu để phục vụ vấn đáp cá nhân.
2. **Hàm công khai bắt buộc (Mục 5.2 — lớp vỏ mỏng gọi lớp tương ứng):**
   - Trong `src/tac_vu_hf/phan_tich.py`:
     ```python
     def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
         ...

     def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
         ...
     ```
   - Trong `src/tac_vu_hf/bieu_do.py`:
     ```python
     def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
         ...
     ```
   - Lưu ý: Chỉ `ve_bieu_do` được ghi tệp ảnh (và chỉ ghi vào `thu_muc_ra`). Nếu cột trong `theo` không có trong `df`, phát ra ngoại lệ riêng `ThieuCotError`.
3. **Tệp tổng hợp `ket_qua/tom_tat.json` (Mục 5.4):**
   - Ghi các con số trả lời chính cho Câu 1, 2, 3 vào khóa `"ket_qua"` (từ 3 khóa trở lên) và danh sách đường dẫn tương đối của bảng/hình vào `"bang"` và `"hinh"`.
4. **Kiểm thử tự động bằng `pytest` (Mục 5.5):**
   - Trong `tests/test_phan_tich.py`: viết ít nhất 2 test cho `tong_hop` và 2 test cho `tra_loi_cau_hoi` (1 ca thường + 1 ca biên như thiếu cột trong `theo` → `pytest.raises(ThieuCotError)` hoặc bảng rỗng → `pytest.raises(BangRongError)`).
   - Trong `tests/test_bieu_do.py`: viết ít nhất 2 test cho `ve_bieu_do` (1 ca thường kiểm tra tạo ra tệp `.png` hợp lệ > 0 byte trong `tmp_path`, 1 ca biên bảng rỗng/thiếu cột).
   - Chạy `pytest -q` từ thư mục gốc phải qua hết, **không cần mạng và không cần tệp trong `data/`**.

---

## 5. Checklist nghiệm thu Phần B (EDA & Biểu đồ)

- [ ] Làm việc trên nhánh riêng (`feat/phan-tich` hoặc `feat/bieu-do`), có **≥ 10 commit** rõ ràng theo từng bước rồi tạo Pull Request vào `main`.
- [ ] Đọc dữ liệu từ các tệp **`.csv`** trong `data/processed/` và lấy mọi tham số từ `cau_hinh.yaml` (không hardcode đường dẫn).
- [ ] Đủ bảng `.csv` trong `ket_qua/bang/` cho Câu 1, Câu 2, Câu 3 (có ít nhất 1 cột từ nguồn thứ 2 `paper_task_clean.csv`).
- [ ] Đủ biểu đồ `.png` trong `ket_qua/hinh/` (≥ 150 dpi, có nhãn trục + đơn vị + chú giải + `n=`, ghi rõ `2026 (đến 10/2026)`, không dùng `plt.show()`, không dùng pie chart > 6 nhóm, không dùng 2 trục tung khác đơn vị).
- [ ] `no_pipeline_tag` (`Unknown`) được hiển thị riêng, không gộp vào `Other`.
- [ ] Hoàn thiện đúng 3 hàm công khai `tong_hop`, `tra_loi_cau_hoi`, `ve_bieu_do` và xuất qua `src/tac_vu_hf/__init__.py`.
- [ ] Cập nhật `tests/test_phan_tich.py` và `tests/test_bieu_do.py`; chạy `pytest -q` xanh toàn bộ.
- [ ] Viết đoạn kết luận 3–5 dòng cho mỗi câu hỏi + mục **Giới hạn kết quả** (selection bias, proxy tốc độ tăng từ dữ liệu snapshot, 2026 mới đến tháng 10, tỷ lệ thiếu `pipeline_tag` 20,43%) để đưa vào `BAO_CAO.pdf` và `SLIDE.pdf`.
