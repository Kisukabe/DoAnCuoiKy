# Từ điển Dữ liệu (Data Dictionary) — Các tệp sau làm sạch (`data/processed/`)

Tài liệu mô tả đầy đủ ý nghĩa, kiểu dữ liệu, đơn vị và miền giá trị của các cột trong 5 tệp Parquet đầu ra từ `python chay.py --buoc lam_sach`.

---

## 1. `models_clean.parquet` (55.736 dòng × 23 cột)
*(Tương tự cấu trúc cho `models_top_likes.parquet` — 50.000 dòng và `models_top_downloads.parquet` — 15.000 dòng)*

| Tên cột | Kiểu dữ liệu | Đơn vị / Miền giá trị | Ý nghĩa & Ghi chú |
| :--- | :--- | :--- | :--- |
| `id` | `string` | Duy nhất (Primary Key) | Định danh kho mô hình trên Hugging Face (`author/model_name`), giữ nguyên hoa/thường. |
| `author` | `string` | Chuỗi tên tổ chức/cá nhân | Tài khoản phát hành kho mô hình. |
| `created` | `datetime64[ns, UTC]` | `2022-03-02` → `2026-10-31` | Thời điểm tạo mô hình chuẩn UTC (0 giá trị lỗi `NaT`). |
| `year` | `Int64` | `2022` – `2026` | Năm tạo mô hình (năm 2026 phủ đến `2026-10-31`). |
| `quarter` | `string` | `2022Q1` – `2026Q4` | Quý tạo mô hình. |
| `age_months` | `float64` | Tháng (`>= 0`) | Tuổi mô hình tính đến cuối ngày khóa sổ `2026-10-31T23:59:59Z` (`((crawl_date - created).days / 30.44).clip(lower=0)`). |
| `task` | `string` | 58 giá trị (57 tác vụ + `no_pipeline_tag`) | Nhãn tác vụ chi tiết (`pipeline_tag` sau chuẩn hóa, khôi phục từ `tags` và gộp alias); dòng không rõ gán `no_pipeline_tag`. |
| `task_group` | `string` | 7 nhóm lớn | Nhóm tác vụ tổng quát ánh xạ qua `data/external/task_mapping.csv` (`NLP`, `Computer Vision`, `Generative Visual`, `Audio / Speech`, `Multimodal`, `Other`, `Unknown`). |
| `task_source` | `string` | `original`, `recovered_from_tags`, `no_pipeline_tag` | Nguồn gốc nhãn `task` (khôi phục được 4.071 dòng từ `tags`, giảm tỷ lệ thiếu từ 27,7% xuống 20,4%). |
| `library` | `string` | Tên thư viện / `null` | Framework chạy mô hình (`transformers`, `diffusers`, `gguf`, `timm`...). |
| `downloads` | `Int64` | Lượt tải (`>= 0`) | **Lượt tải trong 30 ngày gần nhất** tại thời điểm thu thập (dùng cho proxy B1/B3). |
| `downloads_all` | `Int64` | Lượt tải (`>= 0`) | **Tổng lượt tải tích lũy cả đời** (`downloadsAllTime`, dùng cho proxy B2). |
| `likes` | `Int64` | Lượt thích (`>= 0`) | Tổng số lượt người dùng bấm thích mô hình. |
| `trendingScore` | `float64` | Điểm số / `NaN` | Chỉ số thịnh hành tại thời điểm thu thập. |
| `log_downloads` | `float64` | $\ln(1 + \text{downloads})$ | Biến đổi logarit tự nhiên của lượt tải 30 ngày (xử lý lệch phải). |
| `log_downloads_all` | `float64` | $\ln(1 + \text{downloads\_all})$ | Biến đổi logarit tự nhiên của tổng lượt tải cả đời. |
| `log_likes` | `float64` | $\ln(1 + \text{likes})$ | Biến đổi logarit tự nhiên của lượt thích. |
| `likes_per_1k_downloads` | `float64` | Lượt thích / 1.000 lượt tải | Tỷ số mức độ yêu thích trên 1.000 lượt tải 30 ngày. |
| `downloads_per_month` | `float64` | Lượt tải / tháng (`NaN` nếu tuổi < 1 tháng) | **Proxy B2 (tốc độ tích lũy theo tuổi):** `downloads_all / age_months` với `age_months >= 1`. |
| `in_likes_sample` | `bool` | `True` / `False` | `True` nếu mô hình nằm trong mẫu top 50.000 `likes`. |
| `in_downloads_sample` | `bool` | `True` / `False` | `True` nếu mô hình nằm trong mẫu mở rộng 15.000 `downloads` (Dataset 1b). |
| `arxiv_ids` | `list[string]` | Danh sách mã `YYMM.NNNNN` | Các mã bài báo arXiv trích từ `tags` dạng `arxiv:*`. |
| `tags` | `list[string]` | Danh sách chuỗi | Toàn bộ thẻ metadata gốc của mô hình. |

---

## 2. `papers_clean.parquet` (6.114 dòng × 10 cột)

| Tên cột | Kiểu dữ liệu | Ý nghĩa & Ghi chú |
| :--- | :--- | :--- |
| `work_id` | `string` | Mã định danh duy nhất trên OpenAlex (tách từ `https://openalex.org/W...`, 0 trùng lặp). |
| `doi` | `string` | Đường dẫn DOI đã chuyển chữ thường (`lowercase`). |
| `arxiv_id` | `string` / `null` | Mã arXiv trích từ DOI dạng `10.48550/arxiv.<id>` (khớp 3.735/6.114 dòng = 61,1%; phần còn lại mang DOI hội nghị/tạp chí). |
| `arxiv_year` | `Int64` | Năm phát hành bản thảo suy từ 2 chữ số đầu `YYMM` của `arxiv_id` (`null` nếu bài không mang DOI arXiv). |
| `title` | `string` | Tiêu đề bài báo khoa học. |
| `publication_date` | `datetime64[ns]` | Ngày xuất bản trên OpenAlex *(lưu ý: có thể là ngày xuất bản hội nghị/tạp chí, không dùng làm trục thời gian chính)*. |
| `cited_by_count` | `Int64` | Số lượt trích dẫn trên OpenAlex (giữ `NaN` nếu thiếu). |
| `primary_topic_name` | `string` | Tên chủ đề nghiên cứu chính (`primary_topic.display_name`). |
| `primary_topic_field` | `string` | Lĩnh vực lớn (`primary_topic.field.display_name`). |
| `primary_topic_subfield` | `string` | Chuyên ngành (`primary_topic.subfield.display_name`). |

---

## 3. `paper_task_clean.parquet` (18.747 dòng)
Bảng nối nhiều–nhiều giữa `(model_id, arxiv_id, task, task_group)` từ `models_clean.parquet` với `papers_clean.parquet` theo khóa `arxiv_id` (tỷ lệ nối thành công: **3.735 / 6.642 mã arXiv duy nhất = 56,2%**).

> **Lưu ý khi tổng hợp trích dẫn theo tác vụ:** Một bài báo có thể gắn với nhiều mô hình; thành viên EDA cần khử trùng theo `(work_id, task)` trước khi tính tổng hoặc trung vị `cited_by_count`.
