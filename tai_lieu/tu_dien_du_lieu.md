# Từ điển Dữ liệu (Data Dictionary) — Các tệp sau làm sạch (`data/processed/`)

Tài liệu mô tả đầy đủ tên cột, kiểu dữ liệu, đơn vị, miền giá trị, tình trạng khuyết thiếu và ý nghĩa của **4 tệp `.csv` (mã hóa UTF-8-SIG)** được sinh tự động từ lệnh:

```bash
python chay.py --giai-doan lam-sach --cau-hinh cau_hinh.yaml
```

và bảng tra cứu ngoài `data/external/task_mapping.csv`.

> **Lưu ý khi đọc CSV bằng `pandas`:** Nên truyền `dtype={"id": "string", "work_id": "string", "arxiv_id": "string"}` để giữ nguyên mã `arxiv_id` dạng chuỗi (tránh bị ép thành số thực và mất chữ số `0` cuối) và khôi phục danh sách chuỗi ở các cột `tags`, `arxiv_ids` khi cần.

---

## Tổng quan 4 bảng dữ liệu sạch (`data/processed/`)

| Tệp CSV | Số dòng | Số cột | Khóa chính / Khóa duy nhất | Vai trò trong pipeline EDA |
| :--- | ---: | ---: | :--- | :--- |
| `models_clean.csv` | `55.736` | `33` | `id` (0 trùng) | Bảng mô hình AI chính hợp nhất từ `hf_models_likes_raw.jsonl` (50.000) và `hf_models_downloads_raw.jsonl` (15.000). |
| `papers_clean.csv` | `22.609` | `18` | `work_id` (0 trùng) | Bảng bài báo khoa học hợp nhất từ `openalex_papers_raw.jsonl` (6.114) và `hf_daily_papers_raw.jsonl` (18.886). |
| `paper_task_clean.csv` | `5.419` | `19` | `(work_id, task)` (0 trùng) | Bảng liên kết nhiều–nhiều giữa bài báo (`4.263` `work_id` duy nhất) và tác vụ AI (`55` `task`) qua `arxiv_id`. |
| `models_papers_linkage.csv` | `55.736` | `35` | `id` (0 trùng) | Mở rộng của `models_clean.csv` bổ sung `n_linked_papers` và `research_status` (`linked` / `unlinked`) cho Câu 4. |

---

## 1. `models_clean.csv` (`55.736` dòng × `33` cột)

### 1.1. Định danh & siêu dữ liệu gốc từ Hugging Face Hub

| Tên cột | Kiểu dữ liệu | Đơn vị / Miền giá trị | Số ô thiếu | Ý nghĩa & Ghi chú |
| :--- | :--- | :--- | ---: | :--- |
| `_id` | `string` | Mã hex 24 ký tự (duy nhất) | `0` | Định danh nội bộ của bản ghi kho mô hình trên cơ sở dữ liệu Hugging Face. |
| `id` | `string` | `author/model_name` (Primary Key, 55.736 giá trị duy nhất) | `0` | Định danh duy nhất của kho mô hình trên Hugging Face, giữ nguyên hoa/thường. |
| `author` | `string` | Tên tổ chức/cá nhân (`13.444` giá trị) | `0` | Tài khoản phát hành kho mô hình trên Hugging Face. |
| `library_name` | `string` | Tên thư viện (`656` giá trị, VD: `transformers`, `diffusers`, `gguf`) | `16.059` | Framework/thư viện chạy mô hình; thiếu là hợp lệ với kho không khai báo thư viện. |
| `gated` | `string` | `False`, `auto`, `manual` | `0` | Cơ chế kiểm soát quyền truy cập tải trọng số (không chặn, duyệt tự động hoặc duyệt thủ công). |
| `private` | `boolean` | `False` | `0` | Cờ mô hình riêng tư (mọi bản ghi `True` đã bị lọc bỏ). |
| `disabled` | `boolean` | `False` | `0` | Cờ mô hình bị vô hiệu hóa (mọi bản ghi `True` đã bị lọc bỏ). |
| `lastModified` | `string` | Dấu thời gian ISO-8601 UTC | `0` | Thời điểm cập nhật gần nhất của kho mô hình tại lúc thu thập. |
| `trendingScore` | `float64` | Điểm số (`0,0` → `570,0`) | `0` | Điểm xu hướng (trending) trên Hugging Face tại thời điểm thu thập. |
| `cardData` | `string` | Chuỗi từ điển YAML/JSON của Model Card | `3.265` | Siêu dữ liệu trích từ phần đầu tệp `README.md` của mô hình (giấy phép, ngôn ngữ, đánh giá...). |
| `safetensors` | `string` | Chuỗi từ điển số tham số theo kiểu dữ liệu (`BF16`, `F16`, `F32`...) | `31.043` | Thông tin số tham số của trọng số định dạng `safetensors` (nếu có). |
| `tags` | `string` *(list)* | Danh sách thẻ chuỗi không trùng lặp | `0` | Toàn bộ thẻ metadata gốc đã chuẩn hóa thành danh sách duy nhất theo thứ tự xuất hiện. |

### 1.2. Thời gian, nguồn mẫu & phân loại tác vụ

| Tên cột | Kiểu dữ liệu | Đơn vị / Miền giá trị | Số ô thiếu | Ý nghĩa & Ghi chú |
| :--- | :--- | :--- | ---: | :--- |
| `created` | `datetime64[ns, UTC]` | `2022-01-01` → `2026-10-31` (UTC) | `0` | Thời điểm khởi tạo mô hình chuẩn hóa về múi giờ UTC. |
| `year` | `Int64` | Năm (`2022` – `2026`) | `0` | Năm tạo mô hình *(lưu ý: năm 2026 phủ đến ngày khóa sổ `31/10/2026`)*. |
| `quarter` | `string` | Quý (`2022Q1` – `2026Q4`, `20` quý) | `0` | Quý khởi tạo mô hình dùng để phân tích xu hướng ngắn hạn. |
| `age_months` | `float64` | Tháng (`0,0009` → `55,9843`) | `0` | Tuổi mô hình tính đến hết ngày khóa sổ `2026-10-31`: `((end + 1 ngày - created) / 86400 / 30,4375).clip(lower=0)`. |
| `task` | `string` | `58` giá trị (`57` tác vụ chuẩn + `no_pipeline_tag`) | `0` | Nhãn tác vụ chuẩn hóa từ `pipeline_tag` hoặc khôi phục từ `tags`; thiếu/nhập nhằng gán `no_pipeline_tag`. |
| `task_group` | `string` | `7` nhóm (`NLP`, `Computer Vision`, `Generative Visual`, `Audio / Speech`, `Multimodal`, `Other`, `Unknown`) | `0` | Nhóm tác vụ cấp cao ánh xạ từ `task` qua `data/external/task_mapping.csv`. |
| `task_source` | `string` | `pipeline_tag` (`40.277`), `missing` (`14.743`), `tags` (`707`), `ambiguous_tags` (`9`) | `0` | Nguồn gốc suy ra nhãn `task` (đảm bảo minh bạch khi khôi phục nhãn từ `tags`). |
| `source` | `string` | `first_data`, `open_data`, `both` | `0` | Nhãn nguồn mẫu tổng hợp sau khử trùng (`first_data` = mẫu `likes`, `open_data` = mẫu `downloads`, `both` = cả hai). |
| `in_likes_sample` | `boolean` | `True` (`50.000`) / `False` (`5.736`) | `0` | Cờ xác định mô hình thuộc mẫu top 50.000 `likes` (`hf_models_likes_raw.jsonl`). |
| `in_downloads_sample` | `boolean` | `True` (`15.000`) / `False` (`40.736`) | `0` | Cờ xác định mô hình thuộc mẫu top 15.000 `downloads` (`hf_models_downloads_raw.jsonl`). |
| `in_first_data` | `boolean` | `True` / `False` | `0` | Cờ tương đương `in_likes_sample` (giữ tương thích với bộ kiểm thử). |
| `in_open_data` | `boolean` | `True` / `False` | `0` | Cờ tương đương `in_downloads_sample` (giữ tương thích với bộ kiểm thử). |

### 1.3. Chỉ số mức độ phổ biến, biến dẫn xuất & liên kết arXiv

| Tên cột | Kiểu dữ liệu | Đơn vị / Miền giá trị | Số ô thiếu | Ý nghĩa & Ghi chú |
| :--- | :--- | :--- | ---: | :--- |
| `downloads` | `Int64` | Lượt tải (`0` → `161.956.912`) | `0` | **Lượt tải trong 30 ngày gần nhất** tại thời điểm thu thập (dùng cho Câu 2 & proxy B1/B3). |
| `downloads_all` | `Int64` | Lượt tải (`0` → `4.338.554.645`) | `0` | **Tổng lượt tải tích lũy cả đời** (`downloadsAllTime`, dùng cho proxy B2). |
| `likes` | `Int64` | Lượt thích (`0` → `21.936`) | `0` | Tổng số lượt người dùng bấm thích mô hình. |
| `log_downloads` | `float64` | $\ln(1 + \text{downloads})$ (`0,0` → `18,9028`) | `0` | Biến đổi logarit tự nhiên của `downloads` để giảm độ lệch phải khi trực quan hóa & phân tích. |
| `log_downloads_all` | `float64` | $\ln(1 + \text{downloads\_all})$ (`0,0` → `22,1908`) | `0` | Biến đổi logarit tự nhiên của `downloads_all`. |
| `log_likes` | `float64` | $\ln(1 + \text{likes})$ (`0,0` → `9,9959`) | `0` | Biến đổi logarit tự nhiên của `likes`. |
| `downloads_per_month` | `float64` | Lượt tải / tháng (`0,0` → `77.495.946,70`) | `2.647` | **Proxy B2 (tốc độ tích lũy):** `downloads_all / age_months`, gán `NaN` với `2.647` mô hình có `age_months < 1`. |
| `likes_per_1k_downloads` | `float64` | Lượt thích / 1.000 lượt tải (`0,0` → `725.250,0`) | `7.357` | Tỷ lệ `1000 * likes / downloads`, gán `NaN` khi `downloads == 0`. |
| `arxiv_ids` | `string` *(list)* | Danh sách mã arXiv chuẩn (`YYMM.NNNNN` hoặc dạng cũ, bỏ hậu tố `vN`) | `0` | Các mã bài báo arXiv trích từ `tags` có tiền tố `arxiv:` dùng làm khóa ghép sang bảng `papers_clean`. |

---

## 2. `papers_clean.csv` (`22.609` dòng × `18` cột)

Bảng bài báo khoa học hợp nhất từ **OpenAlex** (`3.729` bài chỉ OpenAlex), **Hugging Face Daily Papers** (`17.232` bài chỉ HF) và phần giao của hai nguồn (`1.648` bài thuộc `both`), đã lọc trong khoảng ngày xuất bản `2022-01-01` → `2026-10-31`.

| Tên cột | Kiểu dữ liệu | Đơn vị / Miền giá trị | Số ô thiếu | Ý nghĩa & Ghi chú |
| :--- | :--- | :--- | ---: | :--- |
| `work_id` | `string` | `arxiv:<id>`, `doi:<doi>` hoặc `openalex:<W...>` (Primary Key) | `0` | Khóa định danh hợp nhất duy nhất cho từng bài báo, ưu tiên `arxiv:` để nối hai nguồn không trùng. |
| `openalex_id` | `string` | `W...` (`5.377` giá trị) | `17.232` | Mã công trình trên OpenAlex (chỉ có ở các bài thuộc nguồn OpenAlex hoặc `both`). |
| `doi` | `string` | Chuỗi DOI viết thường (`10.xxxx/...`, bỏ tiền tố URL) | `17.232` | Định danh DOI chuẩn hóa từ OpenAlex. |
| `arxiv_id` | `string` | Mã arXiv duy nhất (`20.584` giá trị, VD: `2403.03206`) | `2.025` | Mã arXiv chính của bài báo (`null` với các bài OpenAlex chỉ có DOI tạp chí/hội nghị). |
| `arxiv_ids` | `string` *(list)* | Danh sách 0 hoặc 1 mã arXiv (`['2403.03206']` hoặc `[]`) | `0` | Dạng danh sách của `arxiv_id` dùng thống nhất khi thực hiện nối nhiều–nhiều với `models_clean`. |
| `title` | `string` | Chuỗi văn bản (`22.309` tiêu đề duy nhất) | `0` | Tiêu đề bài báo khoa học. |
| `publication_date` | `datetime64[ns, UTC]` | `2022-01-01` → `2026-10-31` (UTC) | `0` | Ngày xuất bản bài báo (ưu tiên ngày `publishedAt` trên HF/arXiv khi có mặt ở cả hai nguồn). |
| `year` | `Int64` | Năm (`2022` – `2026`) | `0` | Năm xuất bản suy ra từ `publication_date`. |
| `cited_by_count` | `Int64` | Lượt trích dẫn (`0` → `57.302`) | `17.232` | Số lượt trích dẫn học thuật từ OpenAlex (lấy `max` nếu nhiều bản ghi trùng `work_id`, không cộng dồn). |
| `primary_topic` | `string` | Tên chủ đề nghiên cứu (`185` chủ đề) | `17.232` | Chủ đề nghiên cứu chính (`primary_topic.display_name`) từ OpenAlex. |
| `hf_upvotes` | `Int64` | Lượt bình chọn (`0` → `745`) | `3.729` | Số lượt upvote bài báo trên Hugging Face Daily Papers. |
| `hf_num_comments` | `Int64` | Số bình luận (`0` → `143`) | `3.729` | Số lượt bình luận trên trang bài báo Hugging Face Daily Papers. |
| `hf_github_stars` | `Int64` | Số sao GitHub (`0` → `94.473`) | `10.642` | Số sao GitHub của kho mã nguồn đính kèm bài báo (nếu bài có gắn link GitHub trên HF). |
| `hf_snapshot_date` | `datetime64[ns, UTC]` | Ngày chụp dữ liệu trên HF Daily Papers | `3.729` | Mốc ngày snapshot dùng để ưu tiên giữ bản ghi HF mới nhất khi khử trùng. |
| `hf_withdrawn_at` | `datetime64[ns, UTC]` | Thời điểm rút bài (UTC) | `22.604` | Thời điểm bài báo bị đánh dấu rút (`withdrawn`) trên arXiv/HF (chỉ `5` bản ghi có giá trị). |
| `in_openalex` | `boolean` | `True` (`5.377`) / `False` (`17.232`) | `0` | Cờ xác định bài báo có mặt trong nguồn OpenAlex. |
| `in_huggingface` | `boolean` | `True` (`18.880`) / `False` (`3.729`) | `0` | Cờ xác định bài báo có mặt trong nguồn Hugging Face Daily Papers. |
| `source` | `string` | `huggingface` (`17.232`), `openalex` (`3.729`), `both` (`1.648`) | `0` | Phân loại nguồn gốc của bài báo sau khi hợp nhất hai tập dữ liệu. |

---

## 3. `paper_task_clean.csv` (`5.419` dòng × `19` cột)

Bảng liên kết nhiều–nhiều giữa `papers_clean.csv` và `models_clean.csv` theo khóa `arxiv_id`, đã **khử trùng theo cặp `(work_id, task)`** để mỗi bài báo chỉ được đếm tối đa một lần cho mỗi tác vụ AI (tránh nhân bản `cited_by_count` khi nhiều mô hình cùng dẫn một bài báo).

| Nhóm cột | Các cột cụ thể | Kiểu dữ liệu & Miền giá trị | Ý nghĩa & Ghi chú |
| :--- | :--- | :--- | :--- |
| **Thông tin bài báo (16 cột kế thừa từ `papers_clean`)** | `work_id`, `openalex_id`, `doi`, `title`, `publication_date`, `cited_by_count`, `hf_upvotes`, `hf_num_comments`, `hf_github_stars`, `hf_snapshot_date`, `hf_withdrawn_at`, `primary_topic`, `in_openalex`, `in_huggingface`, `source`, `year` | Giống hệt định nghĩa ở Mục 2 (`4.263` `work_id` duy nhất, `cited_by_count` trong `0` → `57.302`, `hf_withdrawn_at` toàn thiếu `5.419` dòng). | Toàn bộ thuộc tính học thuật và tương tác cộng đồng của bài báo ghép được với ít nhất 1 mô hình. |
| **Khóa nối arXiv (1 cột)** | `arxiv_id` | `string`, `0` ô thiếu (`4.263` mã duy nhất) | Mã arXiv dùng để nối bài báo với tác vụ của mô hình. |
| **Phân loại tác vụ (2 cột kế thừa từ `models_clean`)** | `task`, `task_group` | `string`, `0` ô thiếu (`55` giá trị `task`, `7` nhóm `task_group`) | Tác vụ AI và nhóm tác vụ gắn với bài báo thông qua các mô hình trích dẫn bài báo đó. |

---

## 4. `models_papers_linkage.csv` (`55.736` dòng × `35` cột)

Bao gồm đầy đủ **33 cột của `models_clean.csv`** (Mục 1) cộng thêm **2 cột trạng thái liên kết nghiên cứu** phục vụ phân tích Câu 4 (so sánh phân bố phổ biến và kiểm định Mann-Whitney U giữa mô hình có và không có liên kết bài báo khoa học):

| Tên cột | Kiểu dữ liệu | Đơn vị / Miền giá trị | Số ô thiếu | Ý nghĩa & Ghi chú |
| :--- | :--- | :--- | ---: | :--- |
| `n_linked_papers` | `int64` | Số bài báo (`0` → `23`) | `0` | Số lượng bài báo duy nhất (`work_id`) trong `papers_clean.csv` có mã arXiv trùng khớp với cột `arxiv_ids` của mô hình. |
| `research_status` | `string` | `linked` (`12.401` = `22,25%`) / `unlinked` (`43.335` = `77,75%`) | `0` | Trạng thái liên kết nghiên cứu: `linked` khi `n_linked_papers > 0`, ngược lại là `unlinked`. |

---

## 5. Bảng tra cứu ngoài `data/external/task_mapping.csv` (`58` dòng × `2` cột)

| Tên cột | Kiểu dữ liệu | Miền giá trị | Ý nghĩa & Ghi chú |
| :--- | :--- | :--- | :--- |
| `task` | `string` | `58` giá trị duy nhất (`57` tác vụ chuẩn Hugging Face + `no_pipeline_tag`) | Tên tác vụ chuẩn dạng chữ thường nối bằng dấu gạch nối (VD: `text-generation`, `image-text-to-text`). |
| `task_group` | `string` | `7` nhóm (`NLP`, `Computer Vision`, `Generative Visual`, `Audio / Speech`, `Multimodal`, `Other`, `Unknown`) | Nhóm tác vụ cấp cao dùng cho phân tích tổng quan ở Câu 1, 2, 3. |
