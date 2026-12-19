"""
Hugging Face Hub API Fetcher (PoC & Full Checkpointed Mode).

Thu thập dữ liệu mô hình AI từ Hugging Face Hub REST API với:
- Cursor-based pagination qua HTTP Header `Link: <...>; rel="next"`
- Tham số `expand[]` lấy trọn metadata (safetensors, cardData, downloadsAllTime, tags, createdAt)
- Exponential backoff & retry khi gặp 429 / 5xx
- Checkpoint lưu cursor & ghi tăng dần vào file JSONL
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path
from typing import Any

# Cho phép chạy trực tiếp: python3 src/fetchers/hf_fetcher.py
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.config import (
    BASE_BACKOFF_SECONDS,
    CUTOFF_DATE,
    DEFAULT_TIMEOUT,
    HF_MODELS_API_URL,
    MAX_RETRIES,
    RAW_DIR,
    REQUEST_DELAY_SECONDS,
    START_DATE,
)

EXPAND_FIELDS = [
    "author",
    "createdAt",
    "lastModified",
    "downloads",
    "downloadsAllTime",
    "likes",
    "trendingScore",
    "pipeline_tag",
    "library_name",
    "tags",
    "safetensors",
    "cardData",
    "gated",
    "private",
    "disabled",
]

NEXT_LINK_RE = re.compile(r'<([^>]+)>;\s*rel="next"')


def load_env_file(env_path: Path) -> None:
    """Đọc file .env đơn giản không cần thư viện ngoài."""
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ and value:
            os.environ[key] = value


def build_initial_url(sort: str, direction: int, page_size: int) -> str:
    params: list[tuple[str, str]] = [
        ("sort", sort),
        ("direction", str(direction)),
        ("limit", str(page_size)),
    ]
    for field in EXPAND_FIELDS:
        params.append(("expand[]", field))
    return f"{HF_MODELS_API_URL}?{urllib.parse.urlencode(params)}"


def parse_next_link(link_header: str | None) -> str | None:
    if not link_header:
        return None
    match = NEXT_LINK_RE.search(link_header)
    return match.group(1) if match else None


def fetch_json_page(url: str, token: str | None = None) -> tuple[list[dict[str, Any]], str | None]:
    headers = {
        "Accept": "application/json",
        "User-Agent": "DoAnPython-DataScience-Fetcher/1.0",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    for attempt in range(1, MAX_RETRIES + 1):
        req = urllib.request.Request(url, headers=headers, method="GET")
        try:
            with urllib.request.urlopen(req, timeout=DEFAULT_TIMEOUT) as resp:
                body = resp.read().decode("utf-8")
                data = json.loads(body)
                next_url = parse_next_link(resp.headers.get("Link"))
                return data, next_url
        except urllib.error.HTTPError as exc:
            status = exc.code
            retry_after = exc.headers.get("Retry-After") if exc.headers else None
            if status in (429, 500, 502, 503, 504) and attempt < MAX_RETRIES:
                wait = float(retry_after) if retry_after and retry_after.isdigit() else BASE_BACKOFF_SECONDS * (2 ** (attempt - 1))
                print(f"[WARN] HTTP {status} (lần {attempt}/{MAX_RETRIES}). Chờ {wait:.1f}s rồi thử lại...", file=sys.stderr)
                time.sleep(wait)
                continue
            raise
        except (urllib.error.URLError, TimeoutError) as exc:
            if attempt < MAX_RETRIES:
                wait = BASE_BACKOFF_SECONDS * (2 ** (attempt - 1))
                print(f"[WARN] Lỗi mạng: {exc} (lần {attempt}/{MAX_RETRIES}). Chờ {wait:.1f}s...", file=sys.stderr)
                time.sleep(wait)
                continue
            raise

    raise RuntimeError("Vượt quá số lần retry tối đa.")


def in_date_window(created_at: str | None, start_date: str, cutoff_date: str) -> bool:
    if not created_at:
        return False
    # Chuỗi ISO-8601 UTC so sánh trực tiếp theo thứ tự từ điển được (VD: 2026-10-15T12:00:00.000Z)
    return start_date <= created_at <= cutoff_date


def summarize_records(records: list[dict[str, Any]], start_date: str, cutoff_date: str) -> None:
    total = len(records)
    if total == 0:
        print("Không có bản ghi nào để thống kê.")
        return

    created_dates = [r.get("createdAt") for r in records if r.get("createdAt")]
    in_window = [r for r in records if in_date_window(r.get("createdAt"), start_date, cutoff_date)]

    has_safetensors = sum(1 for r in records if isinstance(r.get("safetensors"), dict) and r["safetensors"].get("total"))
    has_card_data = sum(1 for r in records if isinstance(r.get("cardData"), dict) and len(r["cardData"]) > 0)
    has_pipeline = sum(1 for r in records if r.get("pipeline_tag"))
    has_library = sum(1 for r in records if r.get("library_name"))
    has_dl_all = sum(1 for r in records if r.get("downloadsAllTime") is not None)

    has_arxiv = 0
    has_license = 0
    has_base_model = 0
    pipeline_counter: Counter[str] = Counter()
    month_counter: Counter[str] = Counter()

    for r in records:
        tags = r.get("tags") or []
        if any(t.startswith("arxiv:") for t in tags):
            has_arxiv += 1
        if any(t.startswith("license:") for t in tags):
            has_license += 1
        if any(t.startswith("base_model:") for t in tags):
            has_base_model += 1
        pipeline_counter[r.get("pipeline_tag") or "missing"] += 1
        c_at = r.get("createdAt")
        if c_at and len(c_at) >= 7:
            month_counter[c_at[:7]] += 1

    print("\n" + "=" * 68)
    print(f"TÓM TẮT KHẢO SÁT DỮ LIỆU HUGGING FACE API ({total} mô hình)")
    print("=" * 68)
    print(f"- Khoảng thời gian createdAt : {min(created_dates) if created_dates else 'N/A'}  ->  {max(created_dates) if created_dates else 'N/A'}")
    print(f"- Số model trong [{start_date[:10]} .. {cutoff_date[:10]}]: {len(in_window)}/{total} ({len(in_window)/total*100:.1f}%)")
    print(f"- Có safetensors.total       : {has_safetensors}/{total} ({has_safetensors/total*100:.1f}%)")
    print(f"- Có cardData (YAML header)  : {has_card_data}/{total} ({has_card_data/total*100:.1f}%)")
    print(f"- Có pipeline_tag            : {has_pipeline}/{total} ({has_pipeline/total*100:.1f}%)")
    print(f"- Có library_name            : {has_library}/{total} ({has_library/total*100:.1f}%)")
    print(f"- Có downloadsAllTime        : {has_dl_all}/{total} ({has_dl_all/total*100:.1f}%)")
    print(f"- Có tag license:*           : {has_license}/{total} ({has_license/total*100:.1f}%)")
    print(f"- Có tag base_model:*        : {has_base_model}/{total} ({has_base_model/total*100:.1f}%)")
    print(f"- Có tag arxiv:*             : {has_arxiv}/{total} ({has_arxiv/total*100:.1f}%)")

    print("\nTop 8 pipeline_tag:")
    for tag, cnt in pipeline_counter.most_common(8):
        print(f"  - {tag:<28}: {cnt}")

    print("\nPhân bố theo tháng (8 tháng gần nhất trong mẫu):")
    for month, cnt in sorted(month_counter.items(), reverse=True)[:8]:
        print(f"  - {month}: {cnt}")

    sample = records[0]
    print("\nCác trường (keys) ở bản ghi đầu tiên:")
    print(f"  {sorted(sample.keys())}")
    print(f"  Ví dụ model đầu tiên: id={sample.get('id')}, createdAt={sample.get('createdAt')}, "
          f"likes={sample.get('likes')}, downloads={sample.get('downloads')}, "
          f"safetensors_total={(sample.get('safetensors') or {}).get('total')}")
    print("=" * 68)


def run_fetch(
    mode: str,
    sort: str,
    limit: int,
    page_size: int,
    output_path: Path,
    checkpoint_path: Path,
    filter_dates: bool,
    min_likes: int,
    resume: bool,
) -> None:
    load_env_file(ROOT_DIR / ".env")
    token = os.getenv("HF_TOKEN", "").strip() or None

    next_url: str | None = build_initial_url(sort=sort, direction=-1, page_size=page_size)
    saved_count = 0
    seen_ids: set[str] = set()

    if resume and checkpoint_path.exists():
        ckpt = json.loads(checkpoint_path.read_text(encoding="utf-8"))
        next_url = ckpt.get("next_url")
        saved_count = int(ckpt.get("saved_count", 0))
        if output_path.exists():
            with output_path.open("r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        obj = json.loads(line)
                        if "id" in obj:
                            seen_ids.add(obj["id"])
        print(f"[INFO] Tiếp tục từ checkpoint: đã có {len(seen_ids)} bản ghi, next_url={'có' if next_url else 'hết'}.")
    else:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        if output_path.exists():
            output_path.unlink()

    collected_for_summary: list[dict[str, Any]] = []
    page_num = 0
    stop_early = False

    with output_path.open("a", encoding="utf-8") as out_f:
        while next_url and saved_count < limit and not stop_early:
            page_num += 1
            items, next_url = fetch_json_page(next_url, token=token)
            if not items:
                break

            written_this_page = 0
            for item in items:
                model_id = item.get("id")
                if not model_id or model_id in seen_ids:
                    continue

                # Nếu sort theo likes giảm dần và đã chạm ngưỡng min_likes -> dừng sớm
                if sort == "likes" and min_likes > 0 and (item.get("likes") or 0) < min_likes:
                    stop_early = True
                    break

                if filter_dates and not in_date_window(item.get("createdAt"), START_DATE, CUTOFF_DATE):
                    continue

                seen_ids.add(model_id)
                out_f.write(json.dumps(item, ensure_ascii=False) + "\n")
                saved_count += 1
                written_this_page += 1
                if mode == "poc":
                    collected_for_summary.append(item)

                if saved_count >= limit:
                    break

            out_f.flush()
            checkpoint_path.write_text(
                json.dumps(
                    {
                        "mode": mode,
                        "sort": sort,
                        "saved_count": saved_count,
                        "page_num": page_num,
                        "next_url": next_url,
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
            print(
                f"[Page {page_num}] Nhận {len(items)} | Lưu mới {written_this_page} | "
                f"Tổng đã lưu: {saved_count}/{limit} | Còn trang tiếp: {'Có' if next_url else 'Không'}"
            )

            if next_url and saved_count < limit and not stop_early:
                time.sleep(REQUEST_DELAY_SECONDS)

    print(f"\n[DONE] Đã lưu {saved_count} bản ghi vào: {output_path}")
    if mode == "poc":
        summarize_records(collected_for_summary, START_DATE, CUTOFF_DATE)


def main() -> None:
    parser = argparse.ArgumentParser(description="Thu thập dữ liệu mô hình từ Hugging Face Hub API")
    parser.add_argument("--mode", choices=["poc", "full"], default="poc", help="poc: khảo sát nhanh; full: thu thập quy mô lớn")
    parser.add_argument("--sort", choices=["likes", "downloads", "createdAt", "lastModified"], default="likes", help="Trường sắp xếp giảm dần")
    parser.add_argument("--limit", type=int, default=100, help="Số lượng mô hình tối đa cần lưu")
    parser.add_argument("--page-size", type=int, default=100, help="Số bản ghi mỗi request (tối đa 1000)")
    parser.add_argument("--filter-dates", action="store_true", help=f"Chỉ lưu model có createdAt trong [{START_DATE[:10]}..{CUTOFF_DATE[:10]}]")
    parser.add_argument("--min-likes", type=int, default=0, help="Dừng sớm nếu sort=likes và likes < min-likes")
    parser.add_argument("--resume", action="store_true", help="Tiếp tục từ checkpoint gần nhất")
    parser.add_argument("--output", type=str, default="", help="Đường dẫn file .jsonl đầu ra")
    args = parser.parse_args()

    if args.mode == "poc":
        default_name = "hf_models_poc.jsonl"
    elif args.sort == "downloads":
        default_name = "hf_models_downloads_raw.jsonl"
    else:
        default_name = "hf_models_likes_raw.jsonl"
    output_path = Path(args.output) if args.output else (RAW_DIR / default_name)
    checkpoint_path = output_path.with_suffix(".checkpoint.json")

    run_fetch(
        mode=args.mode,
        sort=args.sort,
        limit=args.limit,
        page_size=args.page_size,
        output_path=output_path,
        checkpoint_path=checkpoint_path,
        filter_dates=args.filter_dates,
        min_likes=args.min_likes,
        resume=args.resume,
    )


if __name__ == "__main__":
    main()
