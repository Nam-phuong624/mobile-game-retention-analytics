# PRD: Ván đầu chắc thắng (First Win)

Trạng thái: đề xuất, chưa phát triển. Kiểm chứng theo `docs/06_ab_test_plan.md`.

## Vấn đề

Nhiều user mới rời ngày cài mà chưa từng thắng một ván, và nhóm này hiếm khi quay lại.

- Trong 4.319 user mới, 1.192 người (28%) có chơi nhưng không thắng ván nào ở ngày cài; thêm 583 người (13%)
  không bắt đầu ván nào.
- D1 của user mới có bắt đầu ván đang ở mức thấp: 18,1% cho cohort tháng 8–9 (loại event hệ thống).

Đối tượng của PRD này là nhóm **có chơi nhưng không thắng**. Họ rời ván theo nhiều cách, phần lớn không phải vì
thua hết bước:

| Trong 1.192 user "chơi mà chưa thắng" | Số user | Tỷ lệ |
|---|---:|---:|
| Từng thua ít nhất 1 ván | 470 | 39% |
| Chưa thua nhưng bấm chơi lại | 312 | 26% |
| Bỏ giữa ván (không thua, không chơi lại, không kết thúc) | 393 | 33% |

Vì vậy can thiệp phải tác động **từ đầu ván**. Chỉ cứu lúc sắp thua sẽ bỏ lỡ phần lớn nhóm này.

## Bằng chứng

| Hành vi ngày cài | User mới | D1 | D7 |
|---|---:|---:|---:|
| Có chơi, chưa thắng | 1.192 | 11,2% | 3,0% |
| Thắng 1–2 ván | 961 | 18,1% | 4,9% |
| Thắng 3–9 ván | 1.214 | 26,0% | 8,1% |

- So trong cùng số ván đã chơi, người có thắng vẫn có D1 cao hơn: 14,3% so với 9,6% (2–3 ván),
  18,6% so với 14,8% (4–9 ván).
- Thua sớm tự nó không đi cùng D1 thấp: người thua trong 3 ván đầu có D1 19,2%, người không thua 17,7%.
  Điều đáng quan tâm là **không thắng được**, không phải từng thua.
- Nguồn: `data/T03_activation_retention.csv`, `data/T04_wins_controlled.csv`, `data/T06_day0_nowin.csv`,
  `data/T06_early_loss.csv`, `data/T03_ab_baseline.csv`, `reports/figures/T04_day0_wins_retention.png`,
  `reports/figures/T04_wins_controlled.png`.
- Đây là tương quan. Vì vậy giải pháp phải qua A/B test trước khi phát hành rộng.

## Giải pháp

Áp dụng cho **3 ván đầu tiên** của user mới, cả hai platform:

| # | Thành phần | Mức ưu tiên | Mô tả |
|---|---|---|---|
| S1 | Ván đầu dễ | Chính | Ván đầu tiên dùng bàn nhỏ (S) với số bước cho phép rộng hơn mức thường |
| S2 | Gợi ý từ nước đầu | Chính | Làm nổi bật màu nên chọn ngay từ đầu ván đầu tiên; ở ván 2–3 chỉ hiện khi người chơi dừng lâu |
| S3 | Cứu thua | Phụ | Sắp thua thì tặng thêm bước miễn phí, một lần mỗi ván, không cần xem quảng cáo |
| S4 | Đo lường | Bắt buộc | Ghi event để biết người chơi dùng gợi ý, được cứu, hoặc bỏ giữa ván |

Event cần thêm: `ftue_hint_shown`, `ftue_hint_used`, `ftue_rescue_shown`, `ftue_game_exit` (kèm số nước đã đi,
ghi ở cả hai nhóm khi rời một ván chưa xong), và user property `ftue_variant`. Bật/tắt qua Firebase Remote Config.

Wireframe: `wireframes/`. User story: `backlog/user_stories.csv`.

## Chỉ số thành công

| Loại | Chỉ số | Hiện tại | Mục tiêu |
|---|---|---|---|
| Giai đoạn 1 | Tỷ lệ thắng ≥ 1 ván ở ngày cài (trên người có bắt đầu ván) | 68,1% | +8 điểm % |
| Giai đoạn 2 | D1 retention (cùng đối tượng) | 18,1% | +4 điểm % |
| Phụ | D7 retention | 5,3% (mọi user mới, cả kỳ) | Không giảm |
| North Star | Weekly Winning Players | xem `data/T03_weekly_north_star.csv` | Tăng theo D1 |

Ước lượng thực tế: nếu toàn bộ nhóm "chưa thắng" đạt D1 như nhóm "thắng 1–2 ván", D1 chung chỉ tăng khoảng
2 điểm %. Mức +4 đòi hỏi họ tiến gần nhóm "thắng 3–9 ván". Xem phần cỡ mẫu trong kế hoạch A/B.

## Ngoài phạm vi

- Cân bằng lại màn 5–9 và màn 27 (Insight 3): làm thành đề xuất riêng.
- Thay đổi giá hoặc gói mua trong app.
- User đã cài từ trước, và user mở app nhưng không bắt đầu ván nào.
- Chế độ thử thách bạn bè và thông báo đẩy.

## Rủi ro

| Rủi ro | Cách giảm |
|---|---|
| Gợi ý từ đầu làm người chơi bấm theo mà không hiểu luật | Chỉ gợi ý liên tục ở ván đầu; theo dõi tỷ lệ thắng ván 2–3 |
| Thêm bước miễn phí làm giảm lượt xem quảng cáo thưởng và mua gói bước | Chỉ áp dụng 3 ván đầu; theo dõi `ad_reward`, `in_app_purchase` |
| Game bị coi là quá dễ, chán nhanh | Theo dõi D7 và số ván mỗi ngày |
| Tác động lên D1 nhỏ hơn MDE, thử nghiệm không kết luận được | Nêu trước trong tiêu chí quyết định; giai đoạn 1 cho tín hiệu sớm về cơ chế |
| Lỗi mới gây crash | Guardrail crash; tắt bằng Remote Config |
| Tương quan không phải nhân quả | Đây là lý do chạy A/B test |
