# PROGRESS

## T00 — Môi trường và hồ sơ dataset
- Xong: `scripts/run_sql.py`, `sql/T00_profile.sql`, `data/T00_profile.json`.
- Dataset: 5.700.000 event, 15.175 user, 114 ngày (2018-06-12 → 2018-10-03), ANDROID + IOS.

## T01 — Từ điển event
- Xong: `docs/01_event_dictionary.md`, `data/T01_*.csv`.
- 37 event. Có kiếm tiền nhưng mỏng: `ad_reward` 354 user, `in_app_purchase` 27 user. `app_remove` chỉ Android.

## T02 — Metric framework
- Xong: `docs/02_metrics.md`. North Star = Weekly Winning Players. Cohort theo `first_open`; gỡ app chỉ Android.
