"""Chạy một file .sql trên BigQuery và lưu kết quả ra CSV hoặc JSON.

Cách dùng:
  python scripts/run_sql.py sql/T00_profile.sql data/T00_profile.json
  python scripts/run_sql.py sql/T01_event_counts.sql data/T01_event_counts.csv

- Luôn dry run trước để ước lượng dung lượng.
- Chặn ở maximum_bytes_billed = 5 GB.
- File .json: kết quả phải đúng 1 dòng, ghi thành một object.
"""
import csv
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google.cloud import bigquery

ROOT = Path(__file__).resolve().parent.parent
MAX_BYTES = 5 * 1024**3


def get_client():
    load_dotenv(ROOT / ".env")
    project = os.getenv("BQ_PROJECT", "")
    if not project or project == "your-gcp-project-id":
        sys.exit("Thiếu BQ_PROJECT trong .env")
    return bigquery.Client(project=project)


def run_query(client, sql):
    """Dry run, kiểm tra ngưỡng, chạy thật. Trả về (tên cột, danh sách dict)."""
    dry = client.query(sql, job_config=bigquery.QueryJobConfig(dry_run=True, use_query_cache=False))
    mb = dry.total_bytes_processed / 1024**2
    print(f"  dry run: {mb:.1f} MB")
    if dry.total_bytes_processed > MAX_BYTES:
        sys.exit("Vượt ngưỡng 5 GB, hãy viết lại truy vấn.")
    job = client.query(sql, job_config=bigquery.QueryJobConfig(maximum_bytes_billed=MAX_BYTES))
    result = job.result()
    columns = [f.name for f in result.schema]
    return columns, [dict(row) for row in result]


def save(columns, rows, out):
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix == ".json":
        if len(rows) != 1:
            sys.exit(f"{out.name}: cần đúng 1 dòng kết quả, nhận {len(rows)}")
        text = json.dumps(rows[0], ensure_ascii=False, indent=2, default=str)
        out.write_text(text + "\n", encoding="utf-8")
    else:
        with out.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


def main(argv):
    if len(argv) != 3:
        sys.exit(__doc__)
    sql_path, out_path = Path(argv[1]), Path(argv[2])
    print(f"==> {sql_path}")
    columns, rows = run_query(get_client(), sql_path.read_text(encoding="utf-8"))
    save(columns, rows, out_path)
    print(f"  lưu {len(rows)} dòng -> {out_path}")


if __name__ == "__main__":
    main(sys.argv)
