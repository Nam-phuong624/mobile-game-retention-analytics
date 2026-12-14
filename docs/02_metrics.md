# Bộ chỉ số sản phẩm — Flood-It!

Tài liệu này chốt **đo cái gì và tính ra sao**. Giá trị thực tế nằm trong `data/T03_*.csv`.
Event được mô tả ở `docs/01_event_dictionary.md`.

## North Star Metric

**Weekly Winning Players (WWP)**: số user thắng ít nhất 1 ván trong tuần
(`level_complete` hoặc `level_complete_quickplay`).

Lý do chọn:

- Thắng một ván là lúc người chơi nhận được giá trị cốt lõi của game giải đố. Chỉ mở app (DAU/WAU) chưa phải giá trị.
- Phủ cả hai chế độ Progressive và Quickplay.
- Đếm **người** thay vì đếm ván: không bị thổi phồng khi người chơi lặp nhiều ván bàn nhỏ.
- Tăng được bằng cả giữ chân (quay lại tuần sau) lẫn trải nghiệm (thắng được ván đầu).
- Đứng trước doanh thu: dataset chỉ có 354 user nhận thưởng quảng cáo và 27 user mua trong app
  (`data/T01_event_counts.csv`), quá mỏng để làm North Star.

Hạn chế: WWP không phản ánh tần suất trong tuần và có thể tăng giả nếu game quá dễ. Vì vậy luôn đọc kèm
chỉ số bảo vệ.

## Chỉ số đầu vào (input metrics)

```
WWP = user mới được kích hoạt + user cũ quay lại và vẫn thắng
```

| Chỉ số | Vai trò | Đội tác động bằng cách |
|---|---|---|
| Activation ngày 0 | User mới thắng ván đầu trong ngày cài | Onboarding, độ khó màn đầu |
| `D1` retention | Lý do quay lại ngay hôm sau | Onboarding, mục tiêu ngắn hạn |
| `D7` retention | Thói quen trong tuần đầu | Nội dung, daily challenge, nhắc lại |
| Level funnel / tỷ lệ qua màn | Điểm rơi của người chơi | Cân bằng độ khó, gợi ý |
| Ván bắt đầu trên mỗi DAU | Độ sâu sử dụng | Chế độ chơi, tốc độ vào ván |

## Chỉ số bảo vệ (guardrail metrics)

| Chỉ số | Bảo vệ khỏi | Ngưỡng cảnh báo đề xuất |
|---|---|---|
| Tỷ lệ gỡ app theo version (Android) | Version mới làm người chơi bỏ đi | Cao hơn version trước ≥ 2 điểm % |
| Crash-free users | Lỗi kỹ thuật | Giảm ≥ 1 điểm % |
| Tỷ lệ thua ván | Game quá khó hoặc quá dễ | Đổi ≥ 5 điểm % theo một trong hai hướng |
| Tỷ lệ user nhận thưởng quảng cáo | Mất nguồn thu | Giảm ≥ 10% tương đối |
| Tỷ lệ user mua trong app | Mất nguồn thu | Theo dõi, không đặt ngưỡng vì mẫu quá nhỏ |

Ngưỡng là đề xuất ban đầu, cần hiệu chỉnh theo biến động hằng tuần thực tế.
