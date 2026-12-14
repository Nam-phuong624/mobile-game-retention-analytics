# Kế hoạch A/B test: Ván đầu chắc thắng

> **Đây là kế hoạch. Thử nghiệm chưa được chạy**, chưa có kết quả nào. Số liệu dưới đây là baseline lịch sử
> và tính toán cỡ mẫu.

Tính lại: `python scripts/sample_size.py` → `data/T06_sample_size.json`.

Một thử nghiệm, **đọc kết quả ở hai mốc đã định trước**:

- **Giai đoạn 1 (khoảng 4 tuần):** can thiệp có làm nhiều người thắng hơn không?
- **Giai đoạn 2 (khoảng 12 tuần tính từ đầu):** thắng nhiều hơn có làm họ quay lại không? Chỉ chạy tiếp nếu giai đoạn 1 đạt.

## Giả thuyết

1. Nếu user mới chơi ván đầu dễ hơn và được gợi ý từ những nước đầu, thì tỷ lệ thắng ít nhất 1 ván ở ngày cài tăng.
2. Nếu tỷ lệ đó tăng, D1 retention tăng theo, vì người chơi trải nghiệm được giá trị cốt lõi ngay ngày đầu.

## Chỉ số chính

| Giai đoạn | Chỉ số | Baseline | MDE (tuyệt đối) |
|---|---|---:|---:|
| 1 | Tỷ lệ thắng ≥ 1 ván ở ngày cài | 68,1% | +8 điểm % |
| 2 | D1 retention, loại event hệ thống | 18,1% | +4 điểm % |

Baseline tính trên 2.292 user mới có bắt đầu ván, cohort 2018-08-01 → 2018-09-30 (`data/T03_ab_baseline.csv`).

Chỉ số của giai đoạn 1 chỉ cho biết **cơ chế có hoạt động**: làm game dễ hơn thì người ta thắng nhiều hơn là điều
dễ đoán. Nó không chứng minh được giá trị sản phẩm. Quyết định phát hành rộng cần thêm giai đoạn 2.

Chỉ số phụ: tỷ lệ bỏ giữa ván đầu, số ván bắt đầu ở ngày cài, D7 retention (chỉ đọc hướng, cỡ mẫu không đủ).

## Chỉ số bảo vệ

| Guardrail | Mốc tham chiếu lịch sử | Xem hằng tuần (dừng khẩn) | Đọc tại mốc 1 và mốc 2 |
|---|---|---|---|
| Tỷ lệ gỡ app trong 7 ngày (Android) | 44,1% (version 2.62) | Nhóm thử cao hơn đối chứng với z > 3 | Cao hơn có ý nghĩa: khoảng tin cậy 95% của (thử − đối chứng) nằm trên 0 |
| Crash trong 7 ngày (Android) | 5,2% (version 2.62) | Như trên | Như trên |
| Tỷ lệ user nhận thưởng quảng cáo | 354 / 15.175 user (cả kỳ) | Không | Giảm ≥ 10% tương đối: chỉ cảnh báo |
| Tỷ lệ user mua trong app | 27 / 15.175 user (cả kỳ) | Không | Chỉ theo dõi |

Nguồn: `data/T03_version_quality.csv`, `data/T01_event_counts.csv`, `data/T00_profile.json`.

Gỡ app và crash chỉ tính trên user **đã đủ 7 ngày quan sát** tại thời điểm đọc (mốc 1 đọc ở ngày 28 nên chỉ gồm
user vào trong 21 ngày đầu).

**Vì sao không dùng ngưỡng cố định** (ví dụ "crash cao hơn ≥ 1 điểm %"): ngưỡng đó nhỏ hơn độ nhiễu của mẫu.
Khi không có tác động nào, quy tắc crash như vậy vẫn kích hoạt 31% số lần ở mốc 1. Ngưỡng "gỡ app ≥ 2 điểm %"
cũng không dùng được: mẫu quá nhỏ để mức 2 điểm phân biệt với nhiễu. Quy tắc mới
báo động giả 2,5% ở mỗi mốc, và khoảng 4,6% cho cả đợt gồm 10 lần xem hằng tuần cùng 2 mốc đọc
(`data/SIM_ab_power.csv`, tính bằng mô phỏng).

**Mức hại phát hiện được** (power 80%, `data/T06_sample_size.json`):

| Guardrail | Mốc 1 (266 user Android mỗi nhóm) | Mốc 2 (1.064 user mỗi nhóm) |
|---|---:|---:|
| Gỡ app | tăng từ 12,1 điểm % | tăng từ 6,1 điểm % |
| Crash | tăng từ 6,8 điểm % | tăng từ 3,0 điểm % |

Mức hại nhỏ hơn có thể lọt qua: **không có cảnh báo không có nghĩa là an toàn**. Riêng crash, nên soát thêm báo cáo
crash theo version (ví dụ Crashlytics) trong đợt phát hành dần. Cỡ mẫu này cũng không đủ để phát hiện thay đổi nhỏ
ở hai chỉ số doanh thu vì tỷ lệ gốc quá thấp.

## Phân nhóm

- **Đơn vị ngẫu nhiên:** `user_pseudo_id`, gán tại `first_open` bằng Firebase Remote Config / A/B Testing.
- **Tỷ lệ:** 50% đối chứng, 50% thử nghiệm. Phân tầng theo platform.
- **Đối tượng phân tích:** user mới **có bắt đầu ít nhất 1 ván** ở ngày cài. Hai nhóm không khác gì nhau trước ván
  đầu tiên, nên lọc như vậy không làm lệch so sánh. Mọi người đã bắt đầu đều được tính theo nhóm được gán.
- **Kiểm tra trước khi đọc kết quả:** sample ratio mismatch, và tỷ lệ user bắt đầu ván đầu phải tương đương
  ở hai nhóm.
- Nên chạy một đợt A/A ngắn để kiểm tra cách gán và ghi event.

**Vì sao không lọc theo "sắp thua":** ván dễ hơn làm nhóm thử ít thua hơn, nên hai nhóm lọc ra không còn so được.
Ngoài ra chỉ 470 / 1.192 user "chơi mà chưa thắng" từng thua một ván (`data/T06_day0_nowin.csv`), và người thua
trong 3 ván đầu không có D1 thấp hơn: 19,2% so với 17,7% (`data/T06_early_loss.csv`).

## Cỡ mẫu

Kiểm định 2 phía, hai tỷ lệ, alpha = 0,05, power = 0,8. Khoảng 37,6 user đủ điều kiện mỗi ngày
(cả hai platform, 100% lưu lượng).

- Giai đoạn 1: `n_per_variant` = **493** user mỗi nhóm, 27 ngày.
- Giai đoạn 2: `n_per_variant` = **1.576** user mỗi nhóm, 84 ngày (gồm cả user của giai đoạn 1).

Đánh đổi giữa MDE và thời gian:

| Giai đoạn | MDE (điểm %) | User mỗi nhóm | Số ngày tuyển |
|---|---:|---:|---:|
| 1 | 5 | 1.304 | 70 |
| 1 | **8** | **493** | **27** |
| 1 | 10 | 308 | 17 |
| 2 | 2 | 6.066 | 323 |
| 2 | 3 | 2.749 | 147 |
| 2 | **4** | **1.576** | **84** |
| 2 | 5 | 1.027 | 55 |

**Cảnh báo về độ nhạy của giai đoạn 2:** ước lượng từ dữ liệu quan sát (xem PRD) là D1 chung tăng khoảng 2 điểm %.
Muốn phát hiện mức đó cần khoảng 11 tháng, không thực tế với lưu lượng này. Thiết kế 84 ngày chỉ phát hiện chắc
được hiệu ứng từ 4 điểm % trở lên.

## Thời gian

| Giai đoạn | Thời lượng |
|---|---|
| Phát triển và gắn event | 1 sprint (2 tuần) |
| QA, A/A, phát hành dần (10% lưu lượng, soát crash) | 1 tuần |
| Tuyển user đến mốc đọc giai đoạn 1 | 28 ngày (4 tuần trọn) |
| Tuyển tiếp đến mốc đọc giai đoạn 2 (nếu chạy tiếp) | thêm 56 ngày, tổng 84 ngày |
| Chờ quan sát D7 của cohort cuối | 7 ngày |
| Phân tích và quyết định | 3 ngày |

Mỗi chỉ số chính đọc **một lần** tại mốc của nó. Ở mốc giai đoạn 1 không xem D1. Trong lúc chạy chỉ xem guardrail,
mỗi tuần một lần, theo ngưỡng dừng khẩn ở trên.

## Tiêu chí quyết định

Mốc giai đoạn 1:

| Kết quả | Quyết định |
|---|---|
| Tỷ lệ thắng tăng, khoảng tin cậy 95% nằm trên 0, guardrail không vi phạm | Chạy tiếp đến mốc giai đoạn 2 |
| Tỷ lệ thắng không tăng rõ | Can thiệp chưa hoạt động: sửa thiết kế, không kết luận về giả thuyết D1 |
| Guardrail chất lượng vi phạm | Tắt bằng Remote Config |

Mốc giai đoạn 2:

| Kết quả | Quyết định |
|---|---|
| D1 tăng, khoảng tin cậy 95% nằm trên 0, guardrail không vi phạm | Phát hành 100% |
| D1 tăng có ý nghĩa nhưng guardrail doanh thu cảnh báo | Giữ ván đầu dễ và gợi ý, chỉnh phần cứu thua, thử lại |
| Khoảng tin cậy chứa 0 | **Không kết luận được.** Không gọi là thất bại; quyết định theo chi phí duy trì và rủi ro, có thể giữ phần rẻ (ván đầu dễ) và tiếp tục đo |
| D1 giảm có ý nghĩa hoặc guardrail chất lượng vi phạm | Tắt bằng Remote Config |
