# MÔ PHỎNG A/B test: Ván đầu chắc thắng

> **MÔ PHỎNG. Đây không phải kết quả thử nghiệm.** Không có người dùng nào được chia nhóm, không có tính năng nào
> được phát hành. User trong tài liệu này là giả, và tác động của can thiệp do người viết **giả định**.
> Mục đích: tập dượt cách đọc kết quả theo `docs/06_ab_test_plan.md` và tìm chỗ yếu của kế hoạch.

Chạy lại: `python scripts/simulate_ab.py` rồi `python scripts/analyze_ab.py`.

## Cái gì thật, cái gì giả

| Thành phần | Nguồn |
|---|---|
| Lượng user mới (43,39 / ngày), tỷ lệ bắt đầu ván (86,6%), tỷ lệ Android (67,4%) | Dữ liệu thật |
| Baseline: thắng ngày cài 68,1%, D1 18,1%, gỡ app 44,1%, crash 5,2% | Dữ liệu thật |
| Tác động lên tỷ lệ thắng: **+8 điểm %** | **Giả định** (bằng MDE giai đoạn 1) |
| Tác động lên D1: **+2 điểm %** | **Giả định** (ước tính thận trọng trong PRD) |
| Tác động lên gỡ app và crash: 0 | **Giả định** |
| Từng user, ngày vào thử nghiệm, nhóm, hành vi | **Giả**, sinh ngẫu nhiên với seed 20261214 |

Tham số đầy đủ: `data/SIM_ab_assumptions.json`. Seed được chọn trước và không đổi sau khi thấy kết quả.

## Kiểm tra trước khi đọc kết quả

| Kiểm tra | Mốc 1 | Mốc 2 |
|---|---:|---:|
| User mới: đối chứng / thử | 595 / 603 | 1.767 / 1.845 |
| Sample ratio mismatch (p) | 0,82 | 0,19 |
| Tỷ lệ bắt đầu ván giữa hai nhóm (p) | 0,40 | 0,14 |

Không có dấu hiệu phân nhóm lỗi.

## Kết quả mô phỏng

![MÔ PHỎNG: chênh lệch giữa hai nhóm](../reports/figures/SIM_ab_effects.png)

| Mốc | Chỉ số | Đối chứng | Thử | Chênh lệch | Khoảng tin cậy 95% | p |
|---|---|---:|---:|---:|---|---:|
| 1 | Thắng ≥ 1 ván ở ngày cài | 68,1% | 77,7% | +9,6 điểm | +4,2 đến +15,0 | 0,0005 |
| 1 | Gỡ app 7 ngày (Android) | 39,1% | 45,0% | +5,9 điểm | −2,5 đến +14,4 | 0,17 |
| 1 | Crash 7 ngày (Android) | 6,8% | 4,6% | −2,2 điểm | −6,1 đến +1,8 | 0,28 |
| 2 | D1 retention | 18,7% | 19,5% | +0,7 điểm | −2,0 đến +3,5 | 0,61 |
| 2 | Gỡ app 7 ngày (Android) | 43,0% | 44,3% | +1,2 điểm | −3,0 đến +5,5 | 0,57 |
| 2 | Crash 7 ngày (Android) | 4,7% | 5,0% | +0,2 điểm | −1,6 đến +2,1 | 0,80 |

Nguồn: `data/SIM_ab_results.csv`. Gỡ app và crash ở mốc 1 chỉ gồm user đã đủ 7 ngày quan sát (vào trong 21 ngày đầu).

Ở mốc 1, gỡ app của nhóm thử cao hơn 5,9 điểm dù tác động được đặt là **0**. Đó là nhiễu: khoảng tin cậy chứa 0,
nên không quy tắc nào kích hoạt, nhưng ai chỉ nhìn con số chênh lệch sẽ tưởng có hại.

## Quyết định theo quy tắc trong kế hoạch

- **Mốc 1: chạy tiếp.** Tỷ lệ thắng tăng, khoảng tin cậy nằm trên 0, không guardrail nào vi phạm.
- **Mốc 2: không kết luận được.** Khoảng tin cậy của D1 chứa 0. Không gọi là thất bại, và cũng không được nói
  "D1 tăng 0,7 điểm".

Trong mô phỏng này tác động thật được đặt là +2 điểm, nhưng lần chạy chỉ đo được +0,7. Thử nghiệm cỡ này không đủ
nhạy để thấy hiệu ứng nhỏ.

Số người có bắt đầu ván ở mốc 2 là 1.506 (đối chứng) và 1.604 (thử), nhóm đối chứng còn thiếu so với 1.576 đã định.
Khi chạy thật, nên đọc khi đủ cỡ mẫu chứ không chỉ theo số ngày.

## Lặp nhiều lần: nếu chạy lại 20.000 lần thì sao

Tỷ lệ số lần thấy nhóm thử tăng **có ý nghĩa thống kê** (`data/SIM_ab_power.csv`):

| Chỉ số | User mỗi nhóm | Tác động thật | Xác suất phát hiện |
|---|---:|---:|---:|
| Thắng ngày cài | 493 | 0 (không tác động) | 2,5% |
| Thắng ngày cài | 493 | +5 điểm | 41% |
| Thắng ngày cài | 493 | +8 điểm | 81% |
| D1 | 1.576 | 0 (không tác động) | 2,7% |
| D1 | 1.576 | +2 điểm | 30% |
| D1 | 1.576 | +4 điểm | 80% |

Cỡ mẫu đạt đúng power khoảng 80% ở MDE đã chọn. Nếu tác động thật lên D1 chỉ là 2 điểm, **khoảng 7 trong 10 lần
thử nghiệm sẽ không thấy gì**.

## Chỗ yếu mà mô phỏng chỉ ra, và đã sửa gì

Bản kế hoạch trước dùng ngưỡng cố định cho hai guardrail, với hai vấn đề khác nhau. Khi không có tác động nào:

| Quy tắc | Báo động giả ở mốc 1 | Ở mốc 2 |
|---|---:|---:|
| Cũ: crash nhóm thử cao hơn ≥ 1 điểm % | 31% | 15% |
| Cũ: gỡ app cao hơn ≥ 2 điểm % **và** có ý nghĩa thống kê | 2,5% | 2,5% |
| Mới: cao hơn có ý nghĩa thống kê (cả hai guardrail) | 2,5% | 2,5% |

- **Crash:** quy tắc cũ báo động giả quá nhiều.
- **Gỡ app:** quy tắc cũ không báo động giả nhiều, nhưng gây hiểu nhầm. Con số "2 điểm %" gợi ý rằng thử nghiệm
  bắt được mức hại đó, trong khi mức nhỏ nhất phát hiện được là 12,1 điểm ở mốc 1 và 6,1 điểm ở mốc 2
  (`data/T06_sample_size.json`). Vì mẫu nhỏ, quy tắc mới ở hai mốc đọc cho kết quả giống hệt quy tắc cũ.

Kế hoạch trong `docs/06_ab_test_plan.md` **đã được sửa**: dừng khẩn hằng tuần khi z > 3, đọc tại hai mốc theo ý
nghĩa thống kê (báo động giả cả đợt khoảng 4,6%), chỉ tính user đủ 7 ngày, và ghi rõ mức hại nhỏ nhất phát hiện được.

Còn một chỗ yếu chưa giải quyết được bằng quy tắc: **giai đoạn 2 dễ không kết luận được** nếu tác động đúng như ước
tính thận trọng.

## Không được dùng tài liệu này để

- nói rằng A/B test đã chạy;
- nói rằng "Ván đầu chắc thắng" làm tăng tỷ lệ thắng hay D1;
- đưa các con số chênh lệch ở trên vào CV như kết quả.
