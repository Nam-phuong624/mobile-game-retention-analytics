# Dựng lại dashboard trên Looker Studio (Data Studio)

Thời gian ước tính: 1–2 giờ. Cần: tài khoản Google đã dùng cho BigQuery và project có BigQuery
(giá trị `BQ_PROJECT` trong `.env`).

Mỗi nguồn dữ liệu dưới đây là một **Custom Query**: mở file SQL tương ứng trong `sql/`, chép toàn bộ nội dung.

## A. Tạo báo cáo và nguồn dữ liệu

1. Mở <https://lookerstudio.google.com> và đăng nhập bằng tài khoản đã dùng cho BigQuery.
2. Bấm **Create → Report**. Ở hộp thoại thêm dữ liệu, chọn connector **BigQuery**, cấp quyền nếu được hỏi.
3. Chọn **Custom Query**, chọn billing project của bạn, dán nội dung `sql/T03_dau.sql`, bấm **Add**.
4. Đổi kiểu trường `event_date` thành **Date** (Resource → Manage added data sources → Edit).
5. Thêm lần lượt các nguồn còn lại bằng **Resource → Manage added data sources → Add a data source**, đặt tên theo bảng:

| Tên nguồn | File SQL | Trường cần đổi kiểu |
|---|---|---|
| DAU | `sql/T03_dau.sql` | `event_date` → Date |
| North Star tuần | `sql/T03_weekly_north_star.sql` | `week_start` → Date |
| Activation | `sql/T03_activation_retention.sql` | `d1_retention`, `d7_retention` → Percent |
| Cohort | `sql/T03_retention_cohort.sql` | `cohort_date` → Date; 2 cột retention → Percent |
| Platform | `sql/T03_platform_compare.sql` | các cột retention → Percent |
| Funnel | `sql/T03_level_funnel.sql` | |
| Độ khó màn | `sql/T03_level_difficulty.sql` | `pass_rate` → Percent; `level` → Number |
| Version | `sql/T03_version_quality.sql` | `d1_retention`, `uninstall_rate`, `crash_rate` → Percent |

## B. Dựng 4 trang

6. Tạo 4 trang (**Page → New page**), đặt tên: `Tổng quan`, `Retention`, `Funnel và độ khó`, `Version`.
7. Trang **Tổng quan**: thêm Scorecard `wwp` (nguồn North Star tuần); thêm Stacked column chart theo `week_start`
   với `wwp` và trường tính mới `wau - wwp`; lọc `days_with_data = 7`.
8. Vẫn trang Tổng quan: thêm Time series, dimension `event_date`, breakdown `platform`, metric `SUM(dau)`.
9. Trang **Retention**: thêm Time series `cohort_date` với hai metric D1, D7. Để không lấy trung bình của tỷ lệ,
   tạo trường `d1_returned = d1_retention * cohort_size`, rồi metric `SUM(d1_returned) / SUM(cohort_size)`
   và lọc bỏ dòng `d1_retention` trống (làm tương tự với D7).
10. Trang Retention: thêm Bar chart ngang từ nguồn Activation, dimension `segment`, metric `d1_retention`,
    lọc `segment_type = day0_wins`, sắp theo `segment` tăng dần. Ghi chú trên biểu đồ: "Tương quan, không phải nhân quả".
11. Trang Retention: thêm Table từ nguồn Platform, hiển thị cả hai định nghĩa retention.
12. Trang **Funnel và độ khó**: thêm Bar chart `step_name` / `users`, sắp theo `step_order` tăng dần.
13. Trang Funnel: thêm Column chart `level` / `pass_rate`, lọc `users_start > 0`, sắp theo `level`, số cột tối đa 30.
14. Trang **Version**: thêm Table với `app_version`, `platform`, `users`, `d1_retention`, `uninstall_rate`, `crash_rate`.
15. Thêm **Date range control** ở trang Tổng quan và **Drop-down list** theo `platform` cho trang dùng trường này.
    Lưu ý: date range chỉ tác động lên biểu đồ có Date range dimension (DAU, North Star, Cohort).

## C. Kiểm tra và chia sẻ

16. Đối chiếu ít nhất 3 số với `data/`: DAU một ngày bất kỳ (`data/T03_dau.csv`), số user mở app lần đầu trong funnel
    (`data/T03_level_funnel.csv`), tỷ lệ qua màn 27 (`data/T03_level_difficulty.csv`).
17. Bấm **Share → Manage access**, đặt "Anyone with the link can view". Nguồn dữ liệu để **Owner's credentials**
    thì người xem không cần quyền BigQuery, nhưng truy vấn tính vào project của bạn.
18. Sao chép link và gắn vào `README.md` và Portfolio.

## Lưu ý chi phí

- Mỗi lần làm mới, các Custom Query quét toàn bộ bảng (khoảng 0,3–1,1 GB mỗi truy vấn). BigQuery Sandbox có
  hạn mức miễn phí hằng tháng; đặt **Data freshness** là 12 giờ cho từng nguồn để không quét lại liên tục.
- Muốn rẻ hơn: lưu kết quả mỗi truy vấn thành bảng trong dataset của bạn rồi trỏ Looker Studio vào bảng đó.
  Sandbox tự xóa bảng sau 60 ngày.
