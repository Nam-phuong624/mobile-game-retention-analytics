# Insight sản phẩm — Flood-It!

Cửa sổ dữ liệu: 2018-06-12 → 2018-10-03. User mới = user có `first_open` (4.319 user theo
`data/T03_level_funnel.csv`). Biểu đồ sinh bằng `scripts/make_figures.py`.

Tóm tắt, xếp theo mức ưu tiên:

| # | Insight | Hành động đề xuất |
|---|---|---|
| 1 | Người không thắng được ở ngày cài hiếm khi quay lại | Bảo đảm ván thắng đầu tiên (đưa vào PRD) |
| 2 | D1 của user mới giảm một nửa từ tháng 6 đến tháng 9 | Tìm nguyên nhân trước khi quy cho sản phẩm |
| 3 | Độ khó dồn ở màn 5–9 và màn 27 | Hỗ trợ tại chỗ, rà lại màn 27 |
| 4 | Retention Android bị thổi phồng bởi việc gỡ app | Sửa định nghĩa chỉ số, theo dõi tỷ lệ gỡ |

### Insight 1: Không thắng ở ngày cài đi kèm retention thấp

Trong 4.319 user mới, 583 người không bắt đầu ván nào và 1.192 người có chơi nhưng không thắng ván nào ở ngày cài,
tổng cộng khoảng 41%. D1 tăng đều theo số ván thắng:

| Hành vi ngày cài | User mới | D1 | D7 |
|---|---:|---:|---:|
| Không bắt đầu ván | 583 | 9,7% | 1,8% |
| Có chơi, chưa thắng | 1.192 | 11,2% | 3,0% |
| Thắng 1–2 ván | 961 | 18,1% | 4,9% |
| Thắng 3–9 ván | 1.214 | 26,0% | 8,1% |
| Thắng từ 10 ván | 369 | 44,2% | 10,1% |

Người chơi nhiều thì cũng thắng nhiều, nên đã so thêm trong cùng nhóm số ván. Người có thắng vẫn có D1 cao hơn
ở cả 4 nhóm: 1 ván (11,1% so với 8,1%), 2–3 ván (14,3% / 9,6%), 4–9 ván (18,6% / 14,8%), từ 10 ván (36,6% / 18,8%).

- Bằng chứng: `data/T03_activation_retention.csv`, `data/T04_wins_controlled.csv`, `reports/figures/T04_day0_wins_retention.png`, `reports/figures/T04_wins_controlled.png`
- Đề xuất: thiết kế để user mới gần như chắc chắn thắng ván đầu, can thiệp ngay từ đầu ván (bàn nhỏ, gợi ý từ nước đầu), rồi kiểm chứng bằng A/B test. Trong 1.192 người chơi mà chưa thắng chỉ 470 người từng thua (`data/T06_day0_nowin.csv`), nên chỉ cứu lúc sắp thua là không đủ.
- Độ chắc chắn: đây là **tương quan**. Người giỏi hoặc hứng thú hơn vừa dễ thắng vừa dễ quay lại. Nhóm "1 ván, có thắng" chỉ có 63 user.

### Insight 2: D1 của user mới giảm một nửa theo thời gian

D1 theo tháng cài: 30,4% (tháng 6), 26,3% (tháng 7), 22,7% (tháng 8), 14,5% (tháng 9).

Số iOS cho thấy đây chưa chắc là lỗi của một version. Version 2.6.31 có D1 thấp hơn 2.6.30 khi gộp cả kỳ
(17,3% so với 28,8%), nhưng trong cùng tháng 7 chỉ còn 21,4% so với 24,6%, trên mẫu nhỏ (103 và 138 user).
Trong khi đó riêng 2.6.31 vẫn giảm từ 20,8% (tháng 8) xuống 15,3% (tháng 9).

- Bằng chứng: `data/T03_retention_cohort.csv`, `data/T03_version_quality.csv`, `data/T04_ios_version_by_month.csv`, `reports/figures/T04_retention_trend.png`
- Đề xuất: theo dõi D1 theo cohort tuần và nguồn cài trên dashboard; đối chiếu với lịch chạy quảng cáo và phát hành. Dùng baseline gần nhất (tháng 8–9) khi lập kế hoạch thử nghiệm.
- Chưa biết: nguyên nhân. Dataset không đủ thông tin chiến dịch cho iOS (`firebase_campaign` chỉ có trên Android).

### Insight 3: Độ khó dồn ở màn 5–9 và màn 27

Màn 1–4 có 73–79% user bắt đầu màn qua được; màn 5–9 chỉ 66–70%. Màn 27 thấp nhất với 36,5%
(731 user bắt đầu, 267 qua), kèm 3.795 lượt thua. Màn 29 là 46,4%.

Trong funnel của user mới, mất mát lớn nằm đúng đoạn này: từ "qua màn 1-5" (1.016 user) xuống "1-7" (669, mất 34%)
và xuống "1-10" (407, mất thêm 39%). Ngoài ra chỉ 2.207 / 4.319 user mới (51%) từng bắt đầu màn 1 của Progressive.

- Bằng chứng: `data/T03_level_difficulty.csv`, `data/T03_level_funnel.csv`, `reports/figures/T04_level_pass_rate.png`, `reports/figures/T04_level_funnel.png`
- Đề xuất: gợi ý hoặc thêm bước sau 2 lần thua liên tiếp ở màn 5–9; rà lại thiết kế màn 27 (và kiểm tra vì sao số người bắt đầu màn 27 nhiều hơn màn 26).
- Độ chắc chắn: tỷ lệ tính trên mọi user; mất mát trong funnel gồm cả người chuyển sang Quickplay, không chỉ do khó.

### Insight 4: Retention Android bị thổi phồng bởi việc gỡ app

Ở version Android chính (2.62), 44,1% user mới gỡ app trong 7 ngày đầu (mẫu đủ 7 ngày: 2.653 user).
Vì `app_remove` cũng là một event, gỡ app vào ngày hôm sau bị tính là "quay lại". D1 Android giảm từ 22,7% xuống
19,8% khi loại event hệ thống. Sau khi sửa, hai platform gần như ngang nhau: D1 19,8% (Android) và 19,1% (iOS),
D7 5,5% và 5,1%.

- Bằng chứng: `data/T03_platform_compare.csv`, `data/T03_version_quality.csv`, `reports/figures/T04_platform_retention.png`
- Đề xuất: đổi định nghĩa retention chính thức sang bản loại event hệ thống; đưa tỷ lệ gỡ app 7 ngày và crash theo version vào dashboard làm guardrail.
- Độ chắc chắn: cao về cách đo. Lý do người dùng gỡ app thì dữ liệu không trả lời được.

## Giới hạn dữ liệu

- **Dữ liệu đã làm mờ** và là mẫu công khai: có NULL, giá trị trống, `<Other>`. Số tuyệt đối không đại diện cho sản phẩm thật.
- **Cũ và ngắn:** năm 2018, 114 ngày. Không đánh giá được mùa vụ hay retention dài hạn.
- **Chỉ 4.319 / 15.175 user có `first_open`;** phân tích user mới không nói gì về người cài từ trước.
- `user_pseudo_id` định danh theo lượt cài: cài lại có thể thành user mới.
- **DAU iOS tháng 6 dao động bất thường** (nhảy giữa khoảng 150 và gần 900, `reports/figures/T04_dau.png`); chưa rõ nguyên nhân.
- `app_remove` chỉ có trên Android; không có `ad_impression` nên không tính được doanh thu quảng cáo.
- Android 2.63 có 55 user mới, D1 bằng 0 và chưa ai đủ 7 ngày quan sát. Có thể là thiết bị thử nghiệm; cần kiểm tra trước khi kết luận.
- D7 dựa trên số người quay lại rất nhỏ ở mỗi cohort ngày, nên chỉ đọc theo nhóm lớn.
- Ý nghĩa event là suy luận (`docs/01_event_dictionary.md`).
