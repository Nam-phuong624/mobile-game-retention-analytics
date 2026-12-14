# PROGRESS

## T00 — Môi trường và hồ sơ dataset
- Xong: `scripts/run_sql.py`, `sql/T00_profile.sql`, `data/T00_profile.json`.
- Dataset: 5.700.000 event, 15.175 user, 114 ngày (2018-06-12 → 2018-10-03), ANDROID + IOS.

## T01 — Từ điển event
- Xong: `docs/01_event_dictionary.md`, `data/T01_*.csv`.
- 37 event. Có kiếm tiền nhưng mỏng: `ad_reward` 354 user, `in_app_purchase` 27 user. `app_remove` chỉ Android.

## T02 — Metric framework
- Xong: `docs/02_metrics.md`. North Star = Weekly Winning Players. Cohort theo `first_open`; gỡ app chỉ Android.

## T03 — Phân tích SQL
- Xong: 5 CSV bắt buộc + `T03_level_difficulty`, `T03_activation_retention`, `T03_weekly_north_star`, `T03_monetization`.
- Lưu ý: D1 Android "active bất kỳ" bị thổi phồng bởi `app_remove`; dùng cột `*_in_app` để ra quyết định.
- Remote `origin` đã thêm (chưa push, người dùng tự push).

## T04 — Insight
- Xong: `scripts/make_figures.py`, 7 hình, `docs/04_insights.md`.
- Insight mạnh nhất: không thắng ở ngày cài → D1 thấp (đã kiểm tra trong cùng nhóm số ván). Dùng cho PRD ở T06.

## T05 — Dashboard
- Xong: `scripts/build_dashboard.py`, `dashboard/index.html` (đã xem ảnh chụp headless), `docs/05_looker_studio_guide.md`.

## T06 — PRD và kế hoạch A/B
- Xong: `docs/06_prd.md`, `docs/06_ab_test_plan.md`, `scripts/sample_size.py`, `data/T06_sample_size.json`.
- Baseline D1 16,9%, MDE +4 điểm, 1.503 user/nhóm, 70 ngày. Hiệu ứng thực tế có thể chỉ ~2 điểm: đã ghi là rủi ro.

## T07 — Wireframe và backlog
- Xong: `scripts/build_wireframes.py`, 3 file trong `wireframes/`, `backlog/user_stories.csv` (10 story, 2 sprint).

## T08 — README và kiểm tra cuối
- Xong: `README.md`, `docs/08_cv_bullets.md`. Việc còn lại của người dùng: `HUMAN_TASKS.md` và `git push`.

## Sau T08 — sửa đề xuất A/B (người dùng duyệt)
- Lý do: chỉ 470/1.192 người chưa thắng từng thua; lọc theo "sắp thua" còn làm lệch hai nhóm.
- Đã sửa PRD, kế hoạch A/B (2 giai đoạn: 493 và 1.576 user/nhóm), wireframe, backlog, README, CV bullets.
- Người dùng yêu cầu không thêm Co-Authored-By; việc viết lại lịch sử cũ và `git push` do người dùng chạy.

## Sau T08 — MÔ PHỎNG A/B test
- Xong: `scripts/simulate_ab.py`, `scripts/analyze_ab.py`, `data/SIM_ab_*`, `docs/09_ab_test_simulation.md`.
- Mô phỏng, không phải kết quả thật. Phát hiện: quy tắc crash hay báo động giả, ngưỡng gỡ app nhỏ hơn độ nhiễu
  (đã sửa, xem mục dưới).

## Sau T08 — sửa guardrail
- Quy tắc mới: xem tuần z > 3, hai mốc theo ý nghĩa thống kê, chỉ user đủ 7 ngày; ghi mức hại phát hiện được.
- Sửa lỗi trong mô phỏng: mốc 1 từng tính cả user chưa đủ 7 ngày cho gỡ app/crash.
