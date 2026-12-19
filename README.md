# Phân tích Cơ cấu và Mức độ Phổ biến các Tác vụ AI trên Hugging Face (2022 – 10/2026)

Đồ án cuối kỳ môn **Python cho Khoa học Dữ liệu**.

## Câu hỏi nghiên cứu
*Cơ cấu các loại tác vụ AI trên Hugging Face thay đổi như thế nào trong giai đoạn 2022 – 2026, và những loại tác vụ nào có mức độ phổ biến, sử dụng nổi bật hơn trong cộng đồng?*

## Nguồn dữ liệu
- **Dataset 1 (Models):** [`Kisukabe/hf-models-raw-2022-2026`](https://huggingface.co/datasets/Kisukabe/hf-models-raw-2022-2026) — gồm mẫu top 50.000 `likes` (`hf_models_likes_raw.jsonl`) và mẫu mở rộng 15.000 `downloads` (`hf_models_downloads_raw.jsonl`), hợp nhất sau làm sạch còn 55.736 mô hình.
- **Dataset 2 (Papers — bổ trợ):** [`Kisukabe/openalex-papers-raw-2022-2026`](https://huggingface.co/datasets/Kisukabe/openalex-papers-raw-2022-2026) — gồm 6.114 bài báo từ OpenAlex (`openalex_papers_raw.jsonl`) và 18.886 bài báo từ Hugging Face Daily Papers (`hf_daily_papers_raw.jsonl`).

## Cấu trúc thư mục
- `cau_hinh.yaml`: Cấu hình tập trung toàn bộ đường dẫn và tham số.
- `chay.py`: Điểm vào duy nhất chạy toàn bộ pipeline (`nap -> lam_sach -> phan_tich -> bieu_do`).
- `src/tac_vu_hf/`: Mã nguồn lõi (`cau_hinh.py`, `lop_co_so.py`, `nap.py`, `lam_sach.py`, `phan_tich.py`, `bieu_do.py`).
- `data/external/task_mapping.csv`: Bảng ánh xạ `task` → `task_group`.
- `tests/`: Kiểm thử tự động với bộ dữ liệu mẫu nhẹ (`tests/du_lieu_mau/`).
- `ket_qua/`: Nhật ký chạy (`nhat_ky.log`), tóm tắt (`tom_tat.json`), bảng (`bang/`) và biểu đồ (`hinh/`).
- `tai_lieu/`: Từ điển dữ liệu (`tu_dien_du_lieu.md`), kế hoạch và hướng dẫn EDA.

## Hướng dẫn chạy
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
pytest -q
```
