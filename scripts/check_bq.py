"""Kiểm tra kết nối BigQuery bằng dry run (không tốn phí truy vấn)."""
import os
import sys

from dotenv import load_dotenv
from google.cloud import bigquery

load_dotenv()
project = os.getenv("BQ_PROJECT", "")
if not project or project == "your-gcp-project-id":
    sys.exit("Thiếu BQ_PROJECT trong .env")

sql = """
SELECT COUNT(*) AS event_count, COUNT(DISTINCT user_pseudo_id) AS user_count
FROM `firebase-public-project.analytics_153293282.events_*`
"""
try:
    client = bigquery.Client(project=project)
    job = client.query(sql, job_config=bigquery.QueryJobConfig(dry_run=True, use_query_cache=False))
except Exception as e:  # noqa: BLE001
    sys.exit(f"Lỗi kết nối BigQuery: {e}")
print(f"OK: project={project}, truy vấn mẫu sẽ quét {job.total_bytes_processed / 1024**2:.1f} MB")
