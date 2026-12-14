# Flood-It! Product Analytics

Case study Product Owner mobile app trên dữ liệu Firebase/GA4 công khai của game giải đố Flood-It!.

## Tóm tắt

- **Câu hỏi:** user mới rời game ở đâu, và nên làm gì trước?
- **Dữ liệu:** 5.700.000 event, 15.175 user, 114 ngày (2018-06-12 → 2018-10-03), Android và iOS.
- **Phát hiện chính:** người không thắng được ván nào ở ngày cài hiếm khi quay lại.
- **Đề xuất:** "Ván đầu chắc thắng" (ván đầu dễ, gợi ý từ nước đầu), kiểm chứng bằng A/B test hai giai đoạn.
- **Trạng thái:** phân tích và đề xuất đã xong; tính năng chưa phát triển, thử nghiệm chưa chạy (chỉ có **mô phỏng**).

Xem nhanh: [PRD](docs/06_prd.md) · [Insight](docs/04_insights.md) · [Dashboard](dashboard/index.html)
(tải về rồi mở bằng trình duyệt).

## Kỹ năng thể hiện

| Kỹ năng | Nơi xem |
|---|---|
| SQL trên BigQuery với Firebase export | [sql/](sql/), [scripts/run_sql.py](scripts/run_sql.py) |
| Hiểu dữ liệu hành vi (event, params) | [docs/01_event_dictionary.md](docs/01_event_dictionary.md) |
| Product Metrics, North Star, guardrail | [docs/02_metrics.md](docs/02_metrics.md) |
| Phân tích UX: funnel, độ khó, retention | [docs/04_insights.md](docs/04_insights.md) |
| Giám sát chất lượng theo version | `data/T03_version_quality.csv` |
| Dashboard, Looker Studio | [dashboard/index.html](dashboard/index.html), [docs/05_looker_studio_guide.md](docs/05_looker_studio_guide.md) |
| PRD, A/B testing, cỡ mẫu | [docs/06_prd.md](docs/06_prd.md), [docs/06_ab_test_plan.md](docs/06_ab_test_plan.md) |
| Wireframe, Agile/Scrum | [wireframes/](wireframes/), [backlog/user_stories.csv](backlog/user_stories.csv) |

## Kết quả chính

### 1. Thắng ngày đầu đi cùng việc quay lại

![Retention theo số ván thắng ở ngày cài](reports/figures/T04_day0_wins_retention.png)

User mới chơi mà không thắng ván nào có D1 11,2%; thắng 3–9 ván là 26,0%; từ 10 ván là 44,2%.
Khi so trong cùng số ván đã chơi, người có thắng vẫn cao hơn (`data/T04_wins_controlled.csv`). Đây là tương quan.

### 2. D1 của user mới giảm một nửa

Từ 30,4% (cài tháng 6) xuống 14,5% (cài tháng 9). Nguyên nhân chưa xác định
(`data/T03_retention_cohort.csv`).

![D1 theo tháng cài](reports/figures/T04_retention_trend.png)

### 3. Tường độ khó

Màn 5–9 chỉ 66–70% user qua được, màn 27 là 36,5% (`data/T03_level_difficulty.csv`).

![Tỷ lệ qua màn](reports/figures/T04_level_pass_rate.png)

### 4. Sửa một sai lệch đo lường

D1 Android là 22,7% nếu tính mọi event, nhưng 19,8% khi bỏ `app_remove` và event hệ thống; khi đó gần bằng iOS
(19,1%). Ở version Android chính, 44,1% user mới gỡ app trong 7 ngày
(`data/T03_platform_compare.csv`, `data/T03_version_quality.csv`).

### Kế hoạch A/B test

Đây là **kế hoạch**, chưa chạy. Đối tượng là user mới có bắt đầu ván (`data/T06_sample_size.json`):

| Giai đoạn | Chỉ số | Baseline | MDE | User mỗi nhóm | Ngày tuyển |
|---|---|---:|---:|---:|---:|
| 1 | Thắng ≥ 1 ván ở ngày cài | 68,1% | +8 điểm % | 493 | 27 |
| 2 | D1 retention | 18,1% | +4 điểm % | 1.576 | 84 |

Một chi tiết định hình thiết kế: chỉ 470 trong 1.192 người chơi mà chưa thắng từng thua một ván
(`data/T06_day0_nowin.csv`), nên can thiệp phải tác động từ đầu ván. Hiệu ứng thực tế lên D1 có thể nhỏ hơn MDE,
khi đó giai đoạn 2 sẽ không kết luận được.

## Mô phỏng A/B test (không phải kết quả thật)

[docs/09_ab_test_simulation.md](docs/09_ab_test_simulation.md) là **mô phỏng**: user giả, tác động do người viết giả định,
baseline lấy từ dữ liệu thật. Nó dùng để tập dượt cách đọc kết quả, không chứng minh giải pháp có hiệu quả.
Mô phỏng chỉ ra hai guardrail trong kế hoạch còn yếu (quy tắc crash hay báo động giả, ngưỡng gỡ app nhỏ hơn độ nhiễu).

## Cấu trúc

```
sql/          truy vấn BigQuery (mỗi file dữ liệu có một file SQL cùng tên)
data/         kết quả truy vấn (CSV, JSON); file SIM_* là dữ liệu mô phỏng
scripts/      chạy SQL, vẽ biểu đồ, dashboard, wireframe, cỡ mẫu
reports/      biểu đồ PNG
docs/         từ điển event, metrics, insight, PRD, kế hoạch A/B, hướng dẫn Looker Studio
dashboard/    dashboard HTML (Plotly)
wireframes/   wireframe low-fi
backlog/      user story, import được vào Jira/Trello
tasks/, gates/  đặc tả từng bước và kiểm định tự động
```

## Cách chạy lại

Cần Python 3.10+, một Google Cloud project có BigQuery (Sandbox đủ dùng) và Application Default Credentials
(`gcloud auth application-default login`).

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                 # điền BQ_PROJECT

# Truy vấn lại dữ liệu (giới hạn 5 GB mỗi truy vấn)
python scripts/run_sql.py sql/T00_profile.sql data/T00_profile.json
for f in sql/T0[1-9]*.sql; do python scripts/run_sql.py "$f" "data/$(basename "$f" .sql).csv"; done

# Sinh lại đầu ra
python scripts/make_figures.py
python scripts/build_dashboard.py
python scripts/sample_size.py
python scripts/build_wireframes.py
python scripts/simulate_ab.py       # MÔ PHỎNG
python scripts/analyze_ab.py

# Kiểm định
python scripts/task.py verify-all
```

## Giới hạn

- Dữ liệu công khai đã **làm mờ**: có NULL, giá trị trống, `<Other>`. Không đại diện cho một sản phẩm đang vận hành.
- Dữ liệu năm 2018, chỉ 114 ngày; 4.319 trong 15.175 user có `first_open`.
- Mọi quan hệ hành vi và retention là tương quan.
- A/B test mới ở mức **kế hoạch**; không có kết quả thử nghiệm nào trong repo này. Các file `SIM_*` là **mô phỏng**.
- Không tính được doanh thu quảng cáo (không có `ad_impression`); `app_remove` chỉ có trên Android.
- Ý nghĩa event được suy luận từ tên và tham số, không có tài liệu gốc.
- DAU iOS tháng 6 dao động bất thường, chưa rõ nguyên nhân.
