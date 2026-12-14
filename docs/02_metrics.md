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

## Công thức

Quy ước chung:

- **User** = `user_pseudo_id` (định danh theo lượt cài, không phải theo người).
- **Ngày** = `event_date` (múi giờ của property).
- **User mới** = user có event `first_open` trong cửa sổ dữ liệu; **ngày cài** = `event_date` đầu tiên của event đó.
- **Active** trong ngày = có ít nhất 1 event bất kỳ trong ngày đó.
- Chỉ số retention của cohort chưa đủ ngày quan sát được **để trống**, không ghi 0.

| Chỉ số | Định nghĩa | Công thức | Event / cột |
|---|---|---|---|
| `DAU` | User active trong ngày | `COUNT(DISTINCT user_pseudo_id)` theo `event_date`, `platform` | mọi event |
| WWP (North Star) | User thắng ≥ 1 ván trong tuần | `COUNT(DISTINCT user_pseudo_id)` theo tuần | `level_complete`, `level_complete_quickplay` |
| Activation ngày 0 | User mới thắng ≥ 1 ván trong ngày cài | user mới thắng ở ngày 0 / user mới | `first_open`, 2 event thắng |
| `D1` retention | Quay lại đúng 1 ngày sau ngày cài | user của cohort active ở ngày +1 / `cohort_size` | `first_open`, mọi event |
| `D7` retention | Quay lại đúng ngày thứ 7 | user của cohort active ở ngày +7 / `cohort_size` | `first_open`, mọi event |
| Level funnel | Tỷ lệ user mới đi qua từng bước | user mới đã qua mọi bước trước và bước này / user mới | `first_open`, `level_start`, `level_complete`, tham số `level` |
| Tỷ lệ qua màn | Độ khó của một màn | user qua màn L / user bắt đầu màn L | `level_start`, `level_complete`, `level` |
| Ván bắt đầu trên mỗi DAU | Độ sâu sử dụng | số event bắt đầu ván / `DAU` | `level_start`, `level_start_quickplay` |
| Tỷ lệ gỡ app theo version | User mới của một version gỡ app trong 7 ngày đầu | user mới của version có `app_remove` ở ngày 0–7 / user mới của version | `app_remove`, `first_open`, `app_info.version` |
| Crash-free users | User không gặp crash | 1 − user có `app_exception` / user active | `app_exception` |
| Tỷ lệ thua ván | Ván thua trên ván có kết quả | thua / (thắng + thua) | `level_fail*`, `level_complete*` |
| Tỷ lệ user nhận thưởng quảng cáo | Mức tiếp cận rewarded ad | user có `ad_reward` / user active | `ad_reward` |
| Tỷ lệ user mua trong app | Chuyển đổi IAP | user có `in_app_purchase` / user active | `in_app_purchase` |

Lưu ý:

- `D1`, `D7` "active bất kỳ" tính cả user chỉ có event hệ thống (ví dụ `app_remove`). Số Android vì thế bị thổi phồng:
  D1 là 22,7% theo "active bất kỳ", còn 19,8% khi loại `app_remove`, `app_update`, `os_update`, `app_clear_data`
  (`data/T03_platform_compare.csv`, cột `d1_retention_in_app`).
- **Khi ra quyết định sản phẩm, dùng bản loại event hệ thống** (`*_in_app`, và `data/T03_activation_retention.csv`).
- Tỷ lệ gỡ app chỉ tính được cho **Android** (`app_remove` không có trên iOS), và chỉ trên cohort đã đủ 7 ngày quan sát.
- Version của user = `app_info.version` tại `first_open`.
