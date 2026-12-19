"""
OpenAlex API Fetcher (100% Free, No API Key Required).

Đọc danh sách `arxiv:YYMM.NNNNN` từ `data/raw/hf_models_likes_raw.jsonl`,
quy đổi sang DOI chuẩn của arXiv (`10.48550/arXiv.<id>`) và truy vấn theo lô
(batch 40 DOI/request) qua OpenAlex API để lấy số lượng trích dẫn (`cited_by_count`),
ngày xuất bản, và quốc gia/viện nghiên cứu của tác giả.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.config import BASE_BACKOFF_SECONDS, DEFAULT_TIMEOUT, MAX_RETRIES, RAW_DIR

ARXIV_TAG_RE = re.compile(r"^arxiv:(\d{4}\.\d{4,5})(?:v\d+)?$", re.IGNORECASE)
OPENALEX_WORKS_URL = "https://api.openalex.org/works"


def extract_unique_arxiv_ids(hf_jsonl_path: Path, max_ids: int = 0) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    with hf_jsonl_path.open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            obj = json.loads(line)
            for tag in obj.get("tags") or []:
                m = ARXIV_TAG_RE.match(str(tag).strip())
                if m:
                    arxiv_id = m.group(1)
                    if arxiv_id not in seen:
                        seen.add(arxiv_id)
                        ordered.append(arxiv_id)
                        if max_ids > 0 and len(ordered) >= max_ids:
                            return ordered
    return ordered


def fetch_openalex_batch(arxiv_ids: list[str], mailto: str) -> list[dict[str, Any]]:
    doi_filter = "|".join(f"https://doi.org/10.48550/arXiv.{aid}" for aid in arxiv_ids)
    params = {
        "filter": f"doi:{doi_filter}",
        "per-page": "50",
        "select": "id,doi,title,publication_date,cited_by_count,authorships,primary_topic",
        "mailto": mailto,
    }
    url = f"{OPENALEX_WORKS_URL}?{urllib.parse.urlencode(params)}"
    headers = {
        "Accept": "application/json",
        "User-Agent": f"DoAnPython-DataScience/1.0 (mailto:{mailto})",
    }

    for attempt in range(1, MAX_RETRIES + 1):
        req = urllib.request.Request(url, headers=headers, method="GET")
        try:
            with urllib.request.urlopen(req, timeout=DEFAULT_TIMEOUT) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
                return payload.get("results", [])
        except urllib.error.HTTPError as exc:
            if exc.code in (429, 500, 502, 503, 504) and attempt < MAX_RETRIES:
                wait = BASE_BACKOFF_SECONDS * (2 ** (attempt - 1))
                print(f"[WARN] OpenAlex HTTP {exc.code} (lần {attempt}/{MAX_RETRIES}). Chờ {wait:.1f}s...", file=sys.stderr)
                time.sleep(wait)
                continue
            raise
        except (urllib.error.URLError, TimeoutError) as exc:
            if attempt < MAX_RETRIES:
                wait = BASE_BACKOFF_SECONDS * (2 ** (attempt - 1))
                print(f"[WARN] Lỗi mạng OpenAlex: {exc}. Chờ {wait:.1f}s...", file=sys.stderr)
                time.sleep(wait)
                continue
            raise
    return []


def run_openalex_fetch(
    hf_input: Path,
    output_path: Path,
    batch_size: int,
    max_ids: int,
    mailto: str,
) -> None:
    if not hf_input.exists():
        raise FileNotFoundError(f"Không tìm thấy file đầu vào: {hf_input}")

    arxiv_ids = extract_unique_arxiv_ids(hf_input, max_ids=max_ids)
    print(f"[INFO] Tìm thấy {len(arxiv_ids)} mã ArXiv duy nhất từ {hf_input.name}.")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.exists():
        output_path.unlink()

    total_saved = 0
    total_batches = (len(arxiv_ids) + batch_size - 1) // batch_size

    with output_path.open("w", encoding="utf-8") as out_f:
        for i in range(0, len(arxiv_ids), batch_size):
            batch = arxiv_ids[i : i + batch_size]
            batch_idx = i // batch_size + 1
            results = fetch_openalex_batch(batch, mailto=mailto)
            for item in results:
                out_f.write(json.dumps(item, ensure_ascii=False) + "\n")
                total_saved += 1
            out_f.flush()
            if batch_idx % 5 == 0 or batch_idx == total_batches:
                print(f"[Batch {batch_idx}/{total_batches}] Đã lưu {total_saved} bài báo OpenAlex.")
            time.sleep(0.15)

    print(f"[DONE] Lưu tổng cộng {total_saved} bài báo vào {output_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Thu thập metadata trích dẫn ArXiv từ OpenAlex API")
    parser.add_argument("--hf-input", type=str, default=str(RAW_DIR / "hf_models_likes_raw.jsonl"))
    parser.add_argument("--output", type=str, default=str(RAW_DIR / "openalex_papers_raw.jsonl"))
    parser.add_argument("--batch-size", type=int, default=40)
    parser.add_argument("--max-ids", type=int, default=0, help="Giới hạn số mã ArXiv (0 = lấy toàn bộ)")
    parser.add_argument("--mailto", type=str, default="student-datascience@example.com")
    args = parser.parse_args()

    run_openalex_fetch(
        hf_input=Path(args.hf_input),
        output_path=Path(args.output),
        batch_size=args.batch_size,
        max_ids=args.max_ids,
        mailto=args.mailto,
    )


if __name__ == "__main__":
    main()
