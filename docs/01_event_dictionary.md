# Từ điển event — Flood-It!

Nguồn: `firebase-public-project.analytics_153293282.events_*`, 114 ngày (2018-06-12 → 2018-10-03), 15.175 user
(`data/T00_profile.json`). Số đếm lấy từ `data/T01_event_counts.csv`, tham số từ `data/T01_event_params.csv`,
giá trị tham số từ `data/T01_param_values.csv`, độ phủ platform từ `data/T01_event_platform.csv`.

> Dataset không kèm tài liệu định nghĩa event. Cột "Ý nghĩa" là **suy luận** từ tên event, tham số và giá trị
> quan sát được, cần xác nhận với đội phát triển trước khi dùng cho quyết định lớn.

## Hai chế độ chơi

- **Progressive** (chơi theo màn): event không có hậu tố, tham số `level`, `level_name`.
- **Quickplay** (chơi nhanh): event có hậu tố `_quickplay`, tham số `board` (S / M / L).

Quickplay được dùng nhiều hơn hẳn: `level_start_quickplay` có 523.430 lượt từ 10.166 user, so với
74.417 lượt `level_start` từ 4.774 user. Với `level_start_quickplay`, bàn S chiếm 441.639 lượt.

## Bảng event (37 event, xếp theo `event_count`)

| Event | Nhóm | Số lượt | Số user | Ý nghĩa (suy luận) | Tham số chính |
|---|---|---:|---:|---|---|
| `screen_view` | Tự động | 2.247.623 | 14.077 | Xem một màn hình | `firebase_screen` |
| `user_engagement` | Tự động | 1.358.958 | 13.588 | App ở foreground | `engagement_time_msec` |
| `level_start_quickplay` | Gameplay | 523.430 | 10.166 | Bắt đầu ván chơi nhanh | `board` |
| `level_end_quickplay` | Gameplay | 349.729 | 8.168 | Kết thúc ván chơi nhanh | `board` |
| `post_score` | Gameplay | 242.051 | 8.580 | Ghi điểm | `score`, `level`, `time` |
| `level_complete_quickplay` | Gameplay | 191.088 | 5.676 | Thắng ván chơi nhanh | `board`, `value` |
| `level_fail_quickplay` | Gameplay | 137.035 | 6.343 | Thua ván chơi nhanh | `board` |
| `level_reset_quickplay` | Gameplay | 122.278 | 3.517 | Chơi lại từ đầu giữa ván | `board` |
| `select_content` | Điều hướng | 105.139 | 11.111 | Chọn chế độ / màn / bàn / IAP | `content_type`, `item_id` |
| `level_start` | Gameplay | 74.417 | 4.774 | Bắt đầu màn (progressive) | `level`, `level_name` |
| `session_start` | Tự động | 74.353 | 12.261 | Bắt đầu phiên | |
| `level_end` | Gameplay | 54.582 | 4.378 | Kết thúc màn | `level`, `level_name` |
| `level_retry` | Gameplay | 43.345 | 3.528 | Thử lại màn | `level` |
| `level_up` | Gameplay | 35.666 | 3.898 | Lên màn | `level` |
| `level_complete` | Gameplay | 33.986 | 3.658 | Qua màn | `level`, `value` |
| `level_retry_quickplay` | Gameplay | 29.939 | 2.940 | Thử lại ván chơi nhanh | `board` |
| `level_fail` | Gameplay | 17.353 | 2.379 | Thua màn | `level` |
| `spend_virtual_currency` | Kinh tế trong game | 9.363 | 2.044 | Tiêu "steps" (tiền ảo) | `value`, `virtual_currency_name` |
| `use_extra_steps` | Kinh tế trong game | 8.945 | 1.884 | Dùng bước đi thêm | `value` |
| `level_reset` | Gameplay | 8.535 | 1.806 | Chơi lại màn từ đầu | `level` |
| `firebase_campaign` | Attribution | 5.411 | 2.735 | Cài đặt/mở từ chiến dịch | `source`, `medium` |
| `app_exception` | Chất lượng | 5.156 | 789 | Crash (`fatal` = 1) | `fatal` |
| `first_open` | Vòng đời | 4.322 | 4.319 | Mở app lần đầu | `previous_first_open_count` |
| `os_update` | Vòng đời | 3.290 | 3.003 | Cập nhật hệ điều hành | `previous_os_version` |
| `no_more_extra_steps` | Kinh tế trong game | 2.792 | 1.193 | Hết bước đi thêm | `value` |
| `app_remove` | Vòng đời | 2.639 | 2.635 | Gỡ app (chỉ Android) | |
| `app_update` | Vòng đời | 2.473 | 2.312 | Cập nhật app | `previous_app_version` |
| `ad_reward` | Kiếm tiền | 1.912 | 354 | Nhận thưởng sau khi xem quảng cáo | `type`, `value`, `ad_unit_code` |
| `completed_5_levels` | Cột mốc | 1.867 | 1.597 | Hoàn thành 5 màn | `level` |
| `error` | Chất lượng | 1.714 | 595 | Lỗi được app ghi lại (chỉ iOS) | `error_value` |
| `challenge_a_friend` | Social | 524 | 246 | Gửi thử thách cho bạn | `board` |
| `in_app_purchase` | Kiếm tiền | 27 | 27 | Mua trong app | `product_name`, `price`, `currency` |
| `dynamic_link_app_open` | Attribution | 19 | 11 | Mở app từ deep link | `source`, `campaign` |
| `app_clear_data` | Vòng đời | 17 | 15 | Xóa dữ liệu app | |
| `dynamic_link_first_open` | Attribution | 16 | 16 | Mở lần đầu từ deep link | `source`, `campaign` |
| `challenge_accepted` | Social | 5 | 4 | Nhận thử thách | `board` |
| `notification_foreground` | Thông báo | 1 | 1 | Nhận thông báo khi app đang mở | `message_name` |

## Sự kiện liên quan kiếm tiền

**Dataset CÓ event kiếm tiền, nhưng dữ liệu rất mỏng.**

| Event | Số lượt | Số user | Nội dung quan sát được |
|---|---:|---:|---|
| `ad_reward` | 1.912 | 354 | Phần thưởng loại `Steps` (1.878 lượt); giá trị 5 (1.282 lượt), 2 (596), 1 (34) |
| `in_app_purchase` | 27 | 27 | `Remove Ads` 12, `Extra Steps Pack 1` 3, `Extra Steps Pack 3` 1, để trống 11 |

- `ad_reward` chỉ có ở 354 / 15.175 user (khoảng 2,3%); `in_app_purchase` ở 27 user (khoảng 0,18%).
- `select_content` với `content_type` = `IAP` có 633 lượt: user chọn mục IAP nhiều hơn số lần mua ghi nhận được.
- `spend_virtual_currency` và `use_extra_steps` là tiền ảo "steps", **không phải doanh thu**.

**Không có:** event hiển thị hay bấm quảng cáo (`ad_impression`, `ad_click`) nên không tính được doanh thu
quảng cáo, eCPM hay ARPDAU. `value` của `ad_reward` là số bước được thưởng, không phải tiền.
`price` của `in_app_purchase` theo nhiều loại tiền (USD, AUD, TWD...) nên tài liệu này không cộng doanh thu.

## Giới hạn khi đọc event

- `app_remove` chỉ ghi nhận trên Android; không so tỷ lệ gỡ app giữa hai platform.
- `error` chỉ có trên iOS; `firebase_campaign` chỉ có trên Android.
- `screen_view` có 2.247.623 lượt nhưng chỉ 50.998 lượt có tham số `firebase_screen`: khó phân tích luồng màn hình.
- `select_content.item_id` lẫn chữ hoa/thường (`quickplay` và `Quickplay`); cần chuẩn hóa trước khi gộp.
- Dữ liệu đã làm mờ: có giá trị trống, NULL và `<Other>`.
