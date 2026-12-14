# Việc bạn tự làm (không nằm trong /goal)

Các việc này cần đăng nhập web hoặc thao tác giao diện, Claude Code không nên tự làm.

## H1 — Phân tích đối thủ bằng Sensor Tower (~2–3 giờ)

Kỹ năng JD: phân tích thị trường, đối thủ cạnh tranh (Sensor Tower, data.ai).

1. Chọn 3 game giải đố tương tự Flood-It! trên CH Play/App Store.
2. Dùng bản miễn phí của Sensor Tower và trang store để điền `templates/H1_competitor_analysis.md`.
3. Sau khi /goal đã xong, lưu thành `docs/H1_competitor_analysis.md` và commit:
   `ALLOW_SETUP=1 git commit -m "[SETUP] thêm phân tích đối thủ"` (PowerShell: `$env:ALLOW_SETUP=1; git commit -m "..."; Remove-Item Env:ALLOW_SETUP`).

## H2 — Dựng lại dashboard trên Looker Studio (~1–2 giờ)

Làm theo `docs/05_looker_studio_guide.md` (Claude viết ở T05). Đây là công cụ "Data Studio" mà JD nhắc tên.
Chia sẻ link xem công khai, gắn vào README và Portfolio.

## H3 — Chứng chỉ Google Analytics (~4–6 giờ)

Học và thi chứng chỉ Google Analytics trên Google Skillshop (miễn phí). Bù khoảng trống "Firebase, Google Analytics".

## H4 — Đăng dự án

1. Đọc lại `docs/` và kiểm tra vài con số với `data/`.
2. Đẩy lên GitHub (repo công khai), thêm link vào Portfolio.
3. Dùng `docs/08_cv_bullets.md` để thêm dự án vào CV, ghi rõ "dữ liệu Firebase công khai".
