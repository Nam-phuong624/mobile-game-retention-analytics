# PRD: Ván đầu chắc thắng (First Win)

Trạng thái: đề xuất, chưa phát triển. Kiểm chứng theo `docs/06_ab_test_plan.md`.

## Vấn đề

Nhiều user mới rời ngày cài mà chưa từng thắng một ván, và nhóm này hiếm khi quay lại.

- Trong 4.319 user mới, 1.192 người (28%) có chơi nhưng không thắng ván nào ở ngày cài; thêm 583 người (13%)
  không bắt đầu ván nào.
- D1 của user mới đang ở mức thấp: 16,9% cho cohort tháng 8–9 (loại event hệ thống).

Đối tượng của PRD này là nhóm **có chơi nhưng không thắng**.

## Bằng chứng

| Hành vi ngày cài | User mới | D1 | D7 |
|---|---:|---:|---:|
| Có chơi, chưa thắng | 1.192 | 11,2% | 3,0% |
| Thắng 1–2 ván | 961 | 18,1% | 4,9% |
| Thắng 3–9 ván | 1.214 | 26,0% | 8,1% |

- So trong cùng số ván đã chơi, người có thắng vẫn có D1 cao hơn: 14,3% so với 9,6% (2–3 ván),
  18,6% so với 14,8% (4–9 ván).
- Nguồn: `data/T03_activation_retention.csv`, `data/T04_wins_controlled.csv`, `data/T03_ab_baseline.csv`,
  `reports/figures/T04_day0_wins_retention.png`, `reports/figures/T04_wins_controlled.png`.
- Đây là tương quan. Vì vậy giải pháp phải qua A/B test trước khi phát hành rộng.

## Giải pháp

Áp dụng cho **3 ván đầu tiên** của user mới, cả hai platform:

| # | Thành phần | Mô tả |
|---|---|---|
| S1 | Ván đầu dễ | Ván đầu tiên dùng bàn nhỏ (S) với số bước cho phép rộng hơn mức thường |
| S2 | Gợi ý nước đi | Khi còn ít bước và chưa phủ xong, làm nổi bật màu nên chọn tiếp theo |
| S3 | Cứu thua | Sắp thua thì tặng thêm bước miễn phí, một lần mỗi ván, không cần xem quảng cáo |
| S4 | Đo lường | Ghi event mới ở cả hai nhóm để so công bằng |

Event cần thêm: `ftue_rescue_eligible` (ghi ở cả nhóm đối chứng tại đúng thời điểm), `ftue_rescue_shown`,
`ftue_hint_used`, và user property `ftue_variant`. Cấu hình bật/tắt qua Firebase Remote Config.

Wireframe: `wireframes/`. User story: `backlog/user_stories.csv`.

## Chỉ số thành công

| Loại | Chỉ số | Hiện tại | Mục tiêu |
|---|---|---|---|
| Chính | D1 retention của user mới | 16,9% (tháng 8–9) | +4 điểm % |
| Kiểm tra cơ chế | Tỷ lệ user mới thắng ≥ 1 ván ở ngày cài | 59% (cả kỳ) | Tăng rõ rệt |
| Phụ | D7 retention | 5,3% (cả kỳ) | Không giảm |
| North Star | Weekly Winning Players | xem `data/T03_weekly_north_star.csv` | Tăng theo D1 |

Ước lượng thực tế: nếu toàn bộ nhóm "chưa thắng" đạt D1 như nhóm "thắng 1–2 ván", D1 chung chỉ tăng khoảng
2 điểm %. Mức +4 đòi hỏi họ tiến gần nhóm "thắng 3–9 ván". Xem phần cỡ mẫu trong kế hoạch A/B.

## Ngoài phạm vi

- Cân bằng lại màn 5–9 và màn 27 (Insight 3): làm thành đề xuất riêng.
- Thay đổi giá hoặc gói mua trong app.
- User đã cài từ trước.
- Chế độ thử thách bạn bè và thông báo đẩy.

## Rủi ro

| Rủi ro | Cách giảm |
|---|---|
| Thêm bước miễn phí làm giảm lượt xem quảng cáo thưởng và mua gói bước | Chỉ áp dụng 3 ván đầu; theo dõi `ad_reward`, `in_app_purchase` |
| Game bị coi là quá dễ, chán nhanh | Theo dõi D7 và số ván mỗi ngày |
| Tác động thật nhỏ hơn MDE, thử nghiệm không kết luận được | Nêu trước trong tiêu chí quyết định; cân nhắc mở rộng S1–S3 nếu chỉ số cơ chế tăng ít |
| Lỗi mới gây crash | Guardrail crash-free; tắt bằng Remote Config |
| Tương quan không phải nhân quả | Đây là lý do chạy A/B test |
