# Phân tích Cơ cấu và Mức độ Phổ biến các Tác vụ AI trên Hugging Face (2022 – 10/2026)

Đồ án cuối kỳ môn **MTH10605 — Python cho Khoa học Dữ liệu**.

## Câu hỏi phân tích

*Cơ cấu các loại tác vụ AI trên Hugging Face thay đổi như thế nào trong giai đoạn 2022 – 10/2026, cơ cấu giữa nhóm mô hình được tải nhiều (`downloads`) và nhóm được yêu thích (`likes`) khác nhau ra sao, những tác vụ nào có mức độ sử dụng nổi bật, và các mô hình có liên kết bài báo khoa học có mức độ phổ biến cao hơn nhóm không liên kết hay không?*

## Nguồn dữ liệu

- **Dataset 1 (Models — Hugging Face Hub):** [`Kisukabe/hf-models-raw-2022-2026`](https://huggingface.co/datasets/Kisukabe/hf-models-raw-2022-2026) *(CC-BY-4.0)*
  - `hf_models_likes_raw.jsonl`: **50.000** mô hình đứng đầu theo lượt yêu thích (`likes`).
  - `hf_models_downloads_raw.jsonl`: **15.000** mô hình mở rộng đứng đầu theo lượt tải (`downloads`).
  - Tổng hợp thô `65.000` bản ghi → sau khử trùng theo `id` và lọc phạm vi `2022-01-01` đến `2026-10-31` còn **55.736** mô hình duy nhất.
- **Dataset 2 (Papers — bổ trợ học thuật):** [`Kisukabe/openalex-papers-raw-2022-2026`](https://huggingface.co/datasets/Kisukabe/openalex-papers-raw-2022-2026) *(CC0-1.0)*
  - `openalex_papers_raw.jsonl`: **6.114** bài báo khoa học trích xuất qua OpenAlex Works API.
  - `hf_daily_papers_raw.jsonl`: **18.886** bài báo từ Hugging Face Daily Papers.
  - Tổng hợp thô `25.000` bản ghi → sau chuẩn hóa, khử trùng theo `work_id` (`arxiv:` → `doi:` → `openalex:`) và lọc phạm vi thời gian còn **22.609** bài báo duy nhất.
- **Bảng tra cứu ngoài:** `data/external/task_mapping.csv` — ánh xạ `57` tác vụ chuẩn + `no_pipeline_tag` vào `7` nhóm tác vụ (`NLP`, `Computer Vision`, `Generative Visual`, `Audio / Speech`, `Multimodal`, `Other`, `Unknown`).

## Cách chạy

### 1. Tải mã nguồn về máy

**Cách 1 — Clone bằng Git (khuyến nghị):**

```bash
git clone https://github.com/Kisukabe/DoAnCuoiKy.git
cd DoAnCuoiKy
```

**Cách 2 — Tải tệp nén ZIP trực tiếp:**
1. Mở trang kho mã [`https://github.com/Kisukabe/DoAnCuoiKy`](https://github.com/Kisukabe/DoAnCuoiKy), chọn **Code → Download ZIP**.
2. Giải nén tệp vừa tải và mở terminal ngay trong thư mục `DoAnCuoiKy`.

> *Ghi chú:* Tài liệu [tai_lieu/HUONG_DAN_GIT_VA_GITHUB.md](tai_lieu/HUONG_DAN_GIT_VA_GITHUB.md) được soạn riêng cho thành viên trong nhóm mới làm quen với Git/GitHub tham khảo và học thao tác cơ bản.

### 2. Tạo môi trường ảo và cài đặt thư viện

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Tải dữ liệu thô vào `data/raw/`

**Cách 1 — Tải tự động bằng một lệnh (khuyến nghị):**
```bash
python chay.py --giai-doan nap --tu-dong-tai --cau-hinh cau_hinh.yaml
```

**Cách 2 — Tải thủ công từ Hugging Face:** tải 4 tệp JSONL dưới đây đặt vào thư mục `data/raw/`:
- Từ [`Kisukabe/hf-models-raw-2022-2026`](https://huggingface.co/datasets/Kisukabe/hf-models-raw-2022-2026): `hf_models_likes_raw.jsonl`, `hf_models_downloads_raw.jsonl`
- Từ [`Kisukabe/openalex-papers-raw-2022-2026`](https://huggingface.co/datasets/Kisukabe/openalex-papers-raw-2022-2026): `openalex_papers_raw.jsonl`, `hf_daily_papers_raw.jsonl`

### 4. Chạy toàn bộ pipeline (chạy offline sau bước 3)

```bash
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

Hoặc chạy riêng từng giai đoạn:

```bash
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do
```

### 5. Chạy kiểm thử tự động (không cần mạng và không cần tệp trong `data/`)

```bash
pytest -q
```

## Cấu trúc thư mục

```text
DoAnCuoiKy/
├── README.md                        # Tài liệu tổng quan và hướng dẫn chạy dự án
├── PHAN_CONG.md                     # Bảng phân công nhiệm vụ và số commit
├── requirements.txt                 # Danh sách phụ thuộc đã ghim phiên bản (==)
├── cau_hinh.yaml                    # Cấu hình tập trung đường dẫn, nguồn và tham số
├── chay.py                          # Điểm vào CLI duy nhất (nap -> lam-sach -> phan-tich -> bieu-do)
├── .gitignore                       # Loại bỏ data/, .venv/, __pycache__/, ket_qua/, .vscode/
├── data/
│   ├── raw/                         # Dữ liệu thô JSONL (chỉ đọc, 4 tệp)
│   ├── external/                    # Bảng ánh xạ task_mapping.csv
│   ├── interim/                     # Thư mục trung gian (nếu cần)
│   └── processed/                   # 4 tệp CSV sạch sinh ra từ mã nguồn
├── src/
│   ├── config.py                    # Cấu hình bổ trợ cho bộ thu thập API
│   ├── fetchers/                    # Script thu thập dữ liệu từ HF Hub API & OpenAlex API
│   └── tac_vu_hf/                   # Gói mã nguồn chính (xuất đúng 6 hàm công khai)
│       ├── __init__.py
│       ├── cau_hinh.py
│       ├── lop_co_so.py
│       ├── nap.py
│       ├── lam_sach.py
│       ├── phan_tich.py
│       └── bieu_do.py
├── tests/
│   ├── conftest.py
│   ├── du_lieu_mau/                 # Dữ liệu mẫu nhẹ (< 100 KB) cho pytest
│   ├── test_nap.py
│   ├── test_lam_sach.py
│   ├── test_models_papers_linkage.py
│   ├── test_phan_tich.py
│   └── test_bieu_do.py
├── notebooks/
│   ├── 1.0-khao-sat-ban-dau.ipynb   # Notebook khảo sát ban đầu
│   └── 2.0-khao-sat-EDA.ipynb       # Notebook khám phá dữ liệu EDA
├── ket_qua/
│   ├── bang/                        # 17 bảng CSV kết quả phân tích
│   ├── hinh/                        # 23 biểu đồ PNG (150 dpi)
│   ├── tom_tat.json                 # Tóm tắt các chỉ số chính và danh sách đầu ra
│   └── nhat_ky.log                  # Nhật ký chạy của pipeline
└── tai_lieu/
    ├── tu_dien_du_lieu.md           # Từ điển dữ liệu chi tiết từng cột
    ├── YEU_CAU_EDA.md               # Đặc tả yêu cầu phân tích EDA
    ├── QUY_TRINH_PHOI_HOP_NHOM.md   # Quy trình phối hợp nhóm
    └── HUONG_DAN_GIT_VA_GITHUB.md   # Tài liệu tự học Git/GitHub cho thành viên mới trong nhóm
```

## Danh sách lớp

| Tên lớp | Tệp chứa | Trách nhiệm |
| :--- | :--- | :--- |
| `CauHinh` | `src/tac_vu_hf/cau_hinh.py` | Lưu trữ bất biến toàn bộ đường dẫn, thông tin nguồn dữ liệu và tham số cấu hình đọc từ `cau_hinh.yaml`. |
| `LopCoSo` | `src/tac_vu_hf/lop_co_so.py` | Lớp trừu tượng (`ABC`) cung cấp logger, lịch sử bước chạy (`__len__`, `__repr__`, `ghi_buoc`) và giao diện `chay()` thống nhất. |
| `LoiDuLieuError` | `src/tac_vu_hf/lop_co_so.py` | Lớp ngoại lệ cơ sở kế thừa `Exception` cho toàn bộ lỗi dữ liệu do chương trình chủ động phát sinh. |
| `BangRongError` | `src/tac_vu_hf/lop_co_so.py` | Phát sinh khi tệp hoặc DataFrame đầu vào/đầu ra không có bản ghi nào. |
| `ThieuCotError` | `src/tac_vu_hf/lop_co_so.py` | Phát sinh khi bảng dữ liệu thiếu cột bắt buộc để xử lý, tổng hợp hoặc vẽ biểu đồ. |
| `CotToanThieuError` | `src/tac_vu_hf/lop_co_so.py` | Phát sinh khi một cột bắt buộc toàn bộ đều là giá trị thiếu (`NaN`/`NA`). |
| `DuLieuKhongHopLeError` | `src/tac_vu_hf/lop_co_so.py` | Phát sinh khi kiểu dữ liệu, cấu hình hoặc cú pháp JSON đầu vào không hợp lệ. |
| `NapDuLieu` | `src/tac_vu_hf/nap.py` | Kiểm tra/tải tệp JSONL từ đĩa hoặc Hugging Face Hub, đọc hợp lệ và nối các nguồn dữ liệu thô. |
| `LamSachModels` | `src/tac_vu_hf/lam_sach.py` | Chuẩn hóa tên cột, ép kiểu, khử trùng theo `id`, lọc phạm vi, chuẩn hóa nhãn tác vụ và sinh biến dẫn xuất cho models. |
| `LamSachPapers` | `src/tac_vu_hf/lam_sach.py` | Chuẩn hóa schema hai nguồn bài báo (OpenAlex & HF Daily Papers), khử trùng theo `work_id` và nối bảng `paper_task_clean`. |
| `PhanTichTacVu` | `src/tac_vu_hf/phan_tich.py` | Tổng hợp thống kê mô tả, cơ cấu thời gian, độ nhạy, xếp hạng độ bền và liên kết nghiên cứu (17 bảng CSV). |
| `VeBieuDoTacVu` | `src/tac_vu_hf/bieu_do.py` | Trực quan hóa kết quả phân tích và xuất 23 biểu đồ PNG (≥ 150 dpi) vào `ket_qua/hinh/`. |

## Quyết định làm sạch dữ liệu

Số liệu đối chiếu trực tiếp từ `thong_ke_lam_sach(models_raw, models_clean)` trên `65.000` bản ghi models thô → `55.736` bản ghi sạch (và `25.000` bản ghi papers thô → `22.609` bài báo sạch):

| Khuyết tật gặp phải | Cách xử lý | Lý do chọn cách đó |
| :--- | :--- | :--- |
| **Bản ghi trùng (`ban_ghi_trung = 9.264`)** do gộp 2 mẫu `likes` (50.000) và `downloads` (15.000) | Gộp theo `id` (khóa chính), giữ đồng thời hai cờ nguồn `in_likes_sample` và `in_downloads_sample`, gộp danh sách `tags` không trùng. | Bảo toàn đủ tập hợp nhất `55.736` mô hình duy nhất mà không làm mất thông tin mô hình xuất hiện ở cả hai mẫu. |
| **Thiếu `pipeline_tag` (`gia_tri_thieu = 707` ô được khôi phục; `14.752` dòng còn thiếu/nhập nhằng)** | Khôi phục nhãn tác vụ duy nhất từ `tags` đối chiếu `task_mapping.csv`; nếu không có hoặc có nhiều hơn 1 tác vụ trùng khớp thì gán `no_pipeline_tag` (nhóm `Unknown`). | Giảm tỷ lệ thiếu nhãn có căn cứ mà không suy đoán chủ quan; hiển thị tách biệt nhóm `Unknown` thay vì xóa hay gộp vào `Other`. |
| **Danh mục chưa chuẩn hóa (`danh_muc_chuan_hoa = 15.459`)** | Chuyển chữ thường, chuẩn hóa khoảng trắng/gạch dưới sang gạch nối và ánh xạ sang 7 nhóm `task_group` qua `data/external/task_mapping.csv`. | Đảm bảo mọi tác vụ và biến thể chính tả quy về cùng một hệ nhãn nhất quán ở cả hai cấp độ `task` và `task_group`. |
| **Kiểu dữ liệu và phạm vi thời gian (`kieu_sai = 0` trên tập models gốc)** | Ép `created` về UTC ISO-8601, các bộ đếm về `Int64`, cờ về `boolean`; lọc giữ mô hình công khai, không âm trong khoảng `2022-01-01` → `2026-10-31`. | Tránh lỗi tính toán số học/thời gian và đảm bảo cùng khung thời gian quan sát; loại `age_months < 1` khi tính `downloads_per_month` (`NaN`) để tránh thổi phồng tốc độ tải của mô hình mới đăng. |
| **Hai nguồn bài báo khác schema & trùng mã arXiv** | Chiếu schema OpenAlex và HF Daily Papers về cùng cấu trúc, khử trùng theo thứ tự khóa `arxiv:` → `doi:` → `openalex:`, lấy `max(cited_by_count)` từ OpenAlex và khử trùng liên kết theo cặp `(work_id, task)`. | Hợp nhất chính xác `25.000` bản ghi thành `22.609` bài báo duy nhất (`1.648` bài trùng giữa hai nguồn) mà không cộng dồn sai lượt trích dẫn. |

## Kết quả chính

Các con số dưới đây trùng khớp hoàn toàn với [ket_qua/tom_tat.json](ket_qua/tom_tat.json) và 17 bảng trong `ket_qua/bang/`:

- **Quy mô dữ liệu sau làm sạch:** `55.736` mô hình (`58` giá trị `task`), `22.609` bài báo khoa học, `5.419` liên kết `(work_id, task)`.
- **Câu 1 — Dịch chuyển cơ cấu tác vụ (2022 – 10/2026):** Nhóm tác vụ có mức tăng tỷ trọng mạnh nhất toàn giai đoạn là **`Multimodal`** với mức tăng **`+18,81` điểm phần trăm** (`18.814958 pp`).
- **Câu 2 — So sánh Top 10.000 `downloads` và Top 10.000 `likes`:**
  - Mức độ chồng lấn: **`3.732`** mô hình chung trên tổng hợp nhất `16.268` mô hình (**chỉ số Jaccard = `0,2294`**).
  - Tương quan hạng Spearman giữa `downloads` và `likes` trên toàn mẫu: **`0,0703`** (`0.070304`), cho thấy mức độ yêu thích và mức độ tải thực tế phân hóa rõ.
  - Theo nhóm tác vụ: `Computer Vision` nghiêng mạnh về lượt tải (`+4,79 pp`), trong khi `Generative Visual` nghiêng rõ về lượt thích (`-7,03 pp`).
- **Câu 3 — Tác vụ sử dụng nổi bật (lọc `n >= 30`):**
  - Tác vụ có trung vị lượt tải 30 ngày cao nhất là **`time-series-forecasting`** (`median_downloads = 19.353`), đồng thời đứng **hạng 1** tổng hợp (góc phần tư **Nổi bật** — `quadrant = Noi bat`, giữ nguyên hạng 1 sau khi loại top 1% outlier).
  - Các tác vụ đứng đầu tiếp theo theo xếp hạng tổng hợp: `token-classification` (hạng 2), `zero-shot-image-classification` (hạng 3), `text-ranking` (hạng 4), `image-classification` (hạng 5).
- **Câu 4 — Liên kết nghiên cứu (`linked` vs `unlinked`):**
  - Nhóm mô hình có liên kết bài báo (`linked`, `n = 12.401`, chiếm `22,25%`) có trung vị lượt tải 30 ngày (`497` vs `281`), lượt thích (`17` vs `12`) và tốc độ tải/tháng (`1.155,6` vs `718,9`) đều cao hơn rõ rệt so với nhóm chưa liên kết (`unlinked`, `n = 43.335`, `77,75%`).
  - Kiểm định Mann-Whitney U hai phía (`alpha = 0,05`) bác bỏ $H_0$ trên cả 3 chỉ số (`p < 1e-66`).

## Môi trường

- **Hệ điều hành đã chạy thử:** macOS `27.0.1` (Apple Silicon)
- **Phiên bản Python:** `Python 3.13.13`
- **Thư viện chính (ghim phiên bản trong `requirements.txt`):** `pandas==3.0.5`, `numpy==2.5.2`, `scipy==1.18.0`, `matplotlib==3.11.2`, `seaborn==0.13.2`, `PyYAML==6.0.3`, `huggingface-hub==2.5.0`, `pytest==9.1.1`.
- **Trạng thái kiểm chứng:** `pytest -q` đạt **43/43 passed**, `python chay.py --giai-doan tat-ca` hoàn tất với mã thoát **0** (xuất đủ `17` bảng CSV và `23` biểu đồ PNG).
