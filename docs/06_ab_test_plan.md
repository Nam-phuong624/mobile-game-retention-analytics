# Kế hoạch A/B test: Ván đầu chắc thắng

> **Đây là kế hoạch. Thử nghiệm chưa được chạy**, chưa có kết quả nào. Số liệu dưới đây là baseline lịch sử
> và tính toán cỡ mẫu.

Tính lại: `python scripts/sample_size.py` → `data/T06_sample_size.json`.

## Giả thuyết

Nếu user mới gần như chắc chắn thắng trong 3 ván đầu (ván đầu dễ, gợi ý, cứu thua), thì D1 retention sẽ tăng,
vì họ trải nghiệm được giá trị cốt lõi của game ngay ngày đầu.

## Chỉ số chính

**D1 retention của user mới**: tỷ lệ user có `first_open` quay lại đúng ngày +1, loại event hệ thống.

- Baseline: **16,9%** (2.647 user mới, cohort 2018-08-01 → 2018-09-30, `data/T03_ab_baseline.csv`).
- MDE: **+4 điểm %** (tuyệt đối).

Chỉ số phụ (không dùng để quyết định một mình): tỷ lệ thắng ≥ 1 ván ở ngày cài (kiểm tra cơ chế có hoạt động),
số ván bắt đầu ở ngày cài, D7 retention (chỉ đọc hướng, cỡ mẫu không đủ).

## Chỉ số bảo vệ

| Guardrail | Mốc tham chiếu lịch sử | Dừng hoặc xem lại khi |
|---|---|---|
| Tỷ lệ gỡ app trong 7 ngày (Android) | 44,1% (version 2.62) | Nhóm thử cao hơn đối chứng ≥ 2 điểm % và có ý nghĩa thống kê |
| Crash trong 7 ngày (Android) | 5,2% (version 2.62) | Cao hơn đối chứng ≥ 1 điểm % |
| Tỷ lệ user nhận thưởng quảng cáo | 354 / 15.175 user (cả kỳ) | Giảm ≥ 10% tương đối: chỉ cảnh báo |
| Tỷ lệ user mua trong app | 27 / 15.175 user (cả kỳ) | Chỉ theo dõi |

Nguồn: `data/T03_version_quality.csv`, `data/T01_event_counts.csv`, `data/T00_profile.json`.
Cỡ mẫu này **không đủ** để phát hiện thay đổi nhỏ ở hai chỉ số doanh thu vì tỷ lệ gốc quá thấp.

## Phân nhóm

- **Đơn vị ngẫu nhiên:** `user_pseudo_id`, gán tại `first_open` bằng Firebase Remote Config / A/B Testing.
- **Tỷ lệ:** 50% đối chứng, 50% thử nghiệm. Phân tầng theo platform.
- **Đối tượng:** mọi user mới (không chỉ người sẽ thua), phân tích theo nhóm được gán (intention-to-treat).
- **Kiểm tra trước khi đọc kết quả:** sample ratio mismatch (tỷ lệ hai nhóm lệch khỏi 50/50) và event
  `ftue_rescue_eligible` xuất hiện với tần suất tương đương ở hai nhóm.
- Nên chạy một đợt A/A ngắn để kiểm tra cách gán và ghi event.

## Cỡ mẫu

Kiểm định 2 phía, hai tỷ lệ, alpha = 0,05, power = 0,8.

- `n_per_variant` = **1.503** user mỗi nhóm (tổng 3.006).
- Lượng user mới đủ điều kiện: khoảng 43,4 user/ngày (cả hai platform, 100% lưu lượng).

Đánh đổi giữa MDE và thời gian:

| MDE (điểm %) | User mỗi nhóm | Số ngày tuyển |
|---:|---:|---:|
| 2 | 5.764 | 266 |
| 3 | 2.617 | 121 |
| **4** | **1.503** | **70** |
| 5 | 981 | 46 |

**Cảnh báo về độ nhạy:** ước lượng từ dữ liệu quan sát (xem PRD) là D1 chung tăng khoảng 2 điểm % trong kịch bản
thận trọng. Muốn phát hiện mức đó cần khoảng 9 tháng, không thực tế với lưu lượng này. Thiết kế 70 ngày chỉ
phát hiện chắc được hiệu ứng từ 4 điểm % trở lên.

## Thời gian

| Giai đoạn | Thời lượng |
|---|---|
| Phát triển và gắn event | 1 sprint (2 tuần) |
| QA, A/A, phát hành dần (10% lưu lượng, soát crash) | 1 tuần |
| Tuyển user | 70 ngày (10 tuần trọn, để cân bằng ngày trong tuần) |
| Chờ quan sát D7 của cohort cuối | 7 ngày |
| Phân tích và quyết định | 3 ngày |

Đọc chỉ số chính **một lần** khi đủ cỡ mẫu. Trong lúc chạy chỉ xem guardrail, không dừng sớm vì D1 "trông tốt".

## Tiêu chí quyết định

| Kết quả | Quyết định |
|---|---|
| D1 tăng, khoảng tin cậy 95% nằm trên 0, guardrail không vi phạm | Phát hành 100% |
| D1 tăng có ý nghĩa nhưng guardrail doanh thu cảnh báo | Giữ S1–S2, chỉnh S3 (cứu thua), thử lại |
| Khoảng tin cậy chứa 0 nhưng tỷ lệ thắng ngày cài tăng rõ | **Không kết luận được.** Không gọi là thất bại; quyết định theo chi phí duy trì và rủi ro, có thể giữ phần rẻ (S1) và tiếp tục đo |
| Tỷ lệ thắng ngày cài không tăng | Can thiệp chưa hoạt động: sửa thiết kế trước, không kết luận về giả thuyết |
| D1 giảm có ý nghĩa hoặc guardrail chất lượng vi phạm | Tắt bằng Remote Config |
