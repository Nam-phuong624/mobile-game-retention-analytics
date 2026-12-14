# Đặc tả task — Flood-It! Product Analytics

Mục tiêu: chứng minh các kỹ năng quan trọng của JD Product Owner mobile app bằng dữ liệu Firebase thật:
Product Metrics, phân tích hành vi người dùng (Firebase/GA4 events), UX analytics, giám sát chất lượng theo version,
dashboard (Data Studio/Looker Studio), A/B testing, wireframe, backlog Agile/Scrum.

Mỗi task có **Đầu ra bắt buộc**: tên file, cột và tiêu đề phải đúng chính xác vì gate kiểm tra tự động.
Được thêm file/cột/mục khác nếu hữu ích.

---

## T00 — Môi trường và hồ sơ dataset

Kỹ năng: làm việc với Firebase export trên BigQuery.

Việc làm:
- Viết `scripts/run_sql.py`: đọc file `.sql`, dry run, chạy với `maximum_bytes_billed` 5 GB, lưu CSV/JSON. Đọc `BQ_PROJECT` từ `.env`.
- Truy vấn hồ sơ dataset: số event, số user, số ngày, ngày đầu/cuối, danh sách platform.

Đầu ra bắt buộc:
- `sql/T00_profile.sql`
- `data/T00_profile.json` với các khóa: `event_count`, `user_count`, `day_count`, `min_date`, `max_date`, `platforms` (list).
  Các số đếm > 0, `platforms` không rỗng.

---

## T01 — Từ điển event (event dictionary)

Kỹ năng: hiểu dữ liệu hành vi từ Firebase.

Đầu ra bắt buộc:
- `sql/T01_event_counts.sql`, `sql/T01_event_params.sql`
- `data/T01_event_counts.csv` — cột `event_name,event_count,user_count`, ít nhất 5 dòng.
- `data/T01_event_params.csv` — cột `event_name,param_key,n`, ít nhất 1 dòng.
- `docs/01_event_dictionary.md`:
  - Bảng mô tả event; phải nhắc tên của **10 event có `event_count` lớn nhất**.
  - Mục có tiêu đề chứa `Sự kiện liên quan kiếm tiền`: nói rõ dataset có hay không có event về quảng cáo/mua trong app
    (dựa trên dữ liệu thật). Nếu không có, nói thẳng là không có.

---

## T02 — Bộ chỉ số sản phẩm (metric framework)

Kỹ năng: xây Product Metrics.

Đầu ra bắt buộc: `docs/02_metrics.md` với các tiêu đề chứa:
- `North Star` (chọn 1 North Star Metric và lý do)
- `Chỉ số đầu vào` (input metrics)
- `Chỉ số bảo vệ` (guardrail metrics)
- `Công thức` (định nghĩa, công thức, event/cột dùng để tính từng chỉ số)

Tài liệu phải định nghĩa tối thiểu: `DAU`, `D1` retention, `D7` retention, tỷ lệ qua màn (level funnel), tỷ lệ gỡ app theo version.

---

## T03 — Phân tích hành vi bằng SQL

Kỹ năng: data-driven, UX analytics, giám sát chất lượng theo version.

Đầu ra bắt buộc (mỗi CSV có file SQL tương ứng cùng tên trong `sql/`):
| File | Cột bắt buộc | Ràng buộc |
|---|---|---|
| `data/T03_dau.csv` | `event_date,platform,dau` | ≥ 30 dòng, `dau` > 0 |
| `data/T03_retention_cohort.csv` | `cohort_date,cohort_size,d1_retention,d7_retention` | ≥ 7 dòng, retention trong [0,1] (được để trống khi cohort chưa đủ ngày) |
| `data/T03_level_funnel.csv` | `step_order,step_name,users` | ≥ 3 bước, `step_order` tăng dần, `users` ≥ 0 |
| `data/T03_platform_compare.csv` | `platform,users,d1_retention,d7_retention` | ≥ 1 dòng |
| `data/T03_version_quality.csv` | `app_version,platform,users,d1_retention,uninstall_rate` | ≥ 2 dòng, tỷ lệ trong [0,1] hoặc để trống |

Định nghĩa: user mới theo `user_first_touch_timestamp` (hoặc event `first_open`); D1/D7 = tỷ lệ user của cohort có event vào đúng ngày thứ 1/7 sau ngày đầu.
Ghi rõ định nghĩa trong comment đầu mỗi file SQL. Nếu T01 cho thấy có event kiếm tiền, có thể thêm `data/T03_monetization.csv` (không bắt buộc).

---

## T04 — Insight và biểu đồ

Kỹ năng: phân tích UX, biến dữ liệu thành quyết định sản phẩm.

Đầu ra bắt buộc:
- Ít nhất 4 file PNG trong `reports/figures/` (vẽ từ CSV của T03 bằng script đã commit, ví dụ `scripts/make_figures.py`).
- `docs/04_insights.md`:
  - Ít nhất 3 mục tiêu đề bắt đầu bằng `### Insight`.
  - Trong mỗi mục: dòng chứa `Bằng chứng` có đường dẫn `data/T03_...csv` tồn tại và đường dẫn `reports/figures/...png` tồn tại; dòng chứa `Đề xuất`.
  - Một mục tiêu đề chứa `Giới hạn dữ liệu`.

---

## T05 — Dashboard

Kỹ năng: visualization (Data Studio/Looker Studio).

Đầu ra bắt buộc:
- `dashboard/index.html` do script đã commit sinh ra (ví dụ `scripts/build_dashboard.py`, Plotly), có 4 phần với `id="overview"`, `id="retention"`, `id="funnel"`, `id="versions"`.
- `docs/05_looker_studio_guide.md`: hướng dẫn từng bước (ít nhất 5 dòng đánh số `1.`, `2.`...) để người dùng tự dựng lại dashboard trên Looker Studio bằng BigQuery connector.

---

## T06 — PRD và kế hoạch A/B test

Kỹ năng: đề xuất tối ưu sản phẩm, quy trình A/B testing.

Chọn insight mạnh nhất từ T04 để viết đề xuất.

Đầu ra bắt buộc:
- `docs/06_prd.md` với tiêu đề chứa: `Vấn đề`, `Bằng chứng`, `Giải pháp`, `Chỉ số thành công`, `Ngoài phạm vi`, `Rủi ro`.
- `docs/06_ab_test_plan.md` với tiêu đề chứa: `Giả thuyết`, `Chỉ số chính`, `Chỉ số bảo vệ`, `Phân nhóm`, `Cỡ mẫu`, `Thời gian`, `Tiêu chí quyết định`.
  Phải ghi con số `n_per_variant` giống file JSON bên dưới.
- `scripts/sample_size.py` và `data/T06_sample_size.json` với khóa:
  `baseline` (tỷ lệ, 0–1, lấy từ dữ liệu T03), `mde_abs` (> 0), `alpha`, `power`, `n_per_variant`, `daily_eligible_users`, `days_needed`,
  `baseline_source` (đường dẫn file `data/T03_...csv` dùng làm baseline).

Công thức cỡ mẫu (kiểm định 2 phía, 2 tỷ lệ, gate tính lại độc lập, sai lệch cho phép 3%):
```
p1 = baseline ; p2 = baseline + mde_abs ; p̄ = (p1 + p2) / 2
n = ( z(1-alpha/2) * sqrt(2 p̄ (1-p̄)) + z(power) * sqrt(p1(1-p1) + p2(1-p2)) )^2 / mde_abs^2
n_per_variant = ceil(n) ; days_needed = ceil(2 * n_per_variant / daily_eligible_users)
```

---

## T07 — Wireframe và backlog Scrum

Kỹ năng: wireframe, Agile/Scrum.

Đầu ra bắt buộc:
- Ít nhất 2 file `wireframes/*.html` (wireframe low-fi cho giải pháp ở T06, khung màn hình điện thoại, có chú thích).
- `backlog/user_stories.csv` (import được vào Jira/Trello) với cột
  `id,sprint,title,user_story,acceptance_criteria,story_points,priority`:
  - ≥ 6 dòng, `id` không trùng
  - `sprint` là `Sprint 1` hoặc `Sprint 2`, dùng cả hai
  - `story_points` thuộc {1,2,3,5,8,13}; `priority` thuộc {Must, Should, Could, Won't}
  - `user_story` bắt đầu bằng `Là ` (Là [vai trò], tôi muốn..., để...)
  - `acceptance_criteria` chứa `Khi` hoặc `Given`

---

## T08 — README case study và kiểm tra cuối

Đầu ra bắt buộc:
- `README.md` với tiêu đề chứa: `Tóm tắt`, `Kỹ năng thể hiện`, `Cấu trúc`, `Cách chạy lại`, `Kết quả chính`, `Giới hạn`.
  Mục giới hạn phải nhắc dữ liệu đã `làm mờ` và A/B test mới ở mức kế hoạch.
- `docs/08_cv_bullets.md`: 2–4 dòng gạch đầu dòng (`- `) để đưa vào CV, chỉ dùng số liệu có trong `data/`.
- Sau khi gate T08 PASS: chạy `python scripts/task.py verify-all`.
