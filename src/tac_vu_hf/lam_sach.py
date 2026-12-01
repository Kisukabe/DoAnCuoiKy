"""Khung mô-đun làm sạch dữ liệu (Dataset 1: Hugging Face models & Dataset 2: OpenAlex papers).

TODO (Bước 2 -> Bước 9): Tự triển khai từng bước theo lộ trình:
- Bước 2: build_colmap, kiem_tra_dau_vao (3 ca biên), chuan_hoa_ten_cot
- Bước 3: khu_trung (loại trùng id, tạo cờ nguồn mẫu, xử lý xung đột)
- Bước 4: ep_kieu (datetime UTC, Int64 nullable, chuan_hoa_tags)
- Bước 5: loc_pham_vi (lọc ngày 2022-2026, loại private/disabled/giá trị âm)
- Bước 6: chuan_hoa_tac_vu (chuẩn hóa task, khôi phục từ tags, gộp alias, gán task_group)
- Bước 7: them_cot_dan_xuat (year, quarter, log1p, age_months, arxiv_ids) & xuất CSV
- Bước 8: LamSachPapers (làm sạch papers, trích arxiv_id bằng regex, merge paper_task)
- Bước 9: 2 hàm công khai bắt buộc theo Mục 5.2: lam_sach(df) và thong_ke_lam_sach(truoc, sau)
"""

from __future__ import annotations
