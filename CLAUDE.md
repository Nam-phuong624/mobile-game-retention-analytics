# CLAUDE.md — Quy tắc làm việc cho dự án Flood-It! Product Analytics

Bạn (Claude Code) đang thực hiện một dự án portfolio cho vị trí **Product Owner mobile app**.
Đặc tả từng task nằm ở `tasks/TASKS.md`. File này là luật làm việc, áp dụng cho mọi lượt.

## 1. Bắt đầu mỗi phiên / sau mỗi lần nén ngữ cảnh

1. Chạy `python scripts/task.py status` để biết task hiện tại và trạng thái.
2. Đọc phần của task hiện tại trong `tasks/TASKS.md`.
3. Đọc `PROGRESS.md` (nếu có) để biết việc đã làm dở.

Trạng thái thật luôn nằm trong file và git, không nằm trong trí nhớ hội thoại.

## 2. Quy trình bắt buộc cho mỗi task (không được bỏ bước)

```
python scripts/task.py start Txx      # chỉ chạy được khi mọi task trước đã PASS
   ... làm việc, mỗi thay đổi logic = 1 commit ...
python scripts/task.py gate Txx       # kiểm định tự động
   FAIL -> đọc lý do, sửa, commit, chạy gate lại
   PASS -> mới được start task kế tiếp
```

- **Mỗi thay đổi logic phải commit ngay** (một file SQL, một script, một tài liệu, một lần sửa lỗi).
  Message bắt buộc dạng `[Txx] mô tả ngắn bằng tiếng Việt`, với `Txx` là task hiện tại.
  Mỗi task cần ít nhất 2 commit công việc (T00 cần ít nhất 1) ngoài commit `start` và `gate passed`.
- Gate chỉ chạy khi working tree sạch (`git status --porcelain` rỗng).
- Không bắt đầu task mới khi task hiện tại chưa PASS. Không làm trước việc của task sau.
- Luôn chạy gate ở foreground và để output hiện trong hội thoại (bộ đánh giá của `/goal` chỉ đọc được hội thoại).
- Cập nhật `PROGRESS.md` (ngắn gọn: task, việc đã xong, việc tiếp theo) và commit cùng công việc.

## 3. Những điều tuyệt đối không làm

- Không sửa, xóa, đổi tên: `gates/`, `scripts/task.py`, `.githooks/`, `tasks/TASKS.md`, `CLAUDE.md`, `GOAL.md`, `.claude/`.
  Gate kiểm tra lịch sử git của các đường dẫn này; mọi thay đổi ngoài commit `[SETUP]` làm toàn bộ dự án FAIL.
- Không sửa tay `tasks/state.json` (chỉ `scripts/task.py` được ghi).
- Không dùng `git commit --no-verify`, `--amend`, `git rebase`, `git reset`, `git push`, `git config`, không đặt biến `ALLOW_SETUP`.
- **Không bịa số liệu.** Mọi con số trong `docs/`, `README.md`, dashboard phải lấy từ file trong `data/`
  do SQL đã commit trong `sql/` sinh ra. Không tạo dữ liệu giả để qua gate.
- Kế hoạch A/B test là **kế hoạch**, không được viết như thể thử nghiệm đã chạy.
  Nếu có mô phỏng, phải ghi rõ "mô phỏng" ở tiêu đề và trong README.
- Không đăng nhập, không xử lý mật khẩu/credential. Nếu BigQuery báo lỗi xác thực hoặc thiếu `BQ_PROJECT`:
  dừng, ghi `BLOCKED.md` (lỗi gặp phải + lệnh người dùng cần chạy), commit, rồi báo người dùng. Không tìm cách vòng.

## 4. Dữ liệu và BigQuery

- Nguồn: `firebase-public-project.analytics_153293282.events_*` (Flood-It!, dữ liệu GA4/Firebase đã làm mờ, ~114 ngày).
- Project tính phí lấy từ biến môi trường `BQ_PROJECT` (file `.env`). Dùng `google-cloud-bigquery` với Application Default Credentials.
- Mọi truy vấn: chạy dry run trước để ước lượng dung lượng, đặt `maximum_bytes_billed = 5 * 1024**3`.
  Chỉ chọn cột cần dùng. Nếu vượt ngưỡng, viết lại truy vấn, không nâng ngưỡng.
- Lưu SQL vào `sql/Txx_ten.sql`, chạy qua một script dùng chung (ví dụ `scripts/run_sql.py`), lưu kết quả CSV (UTF-8) vào `data/`.
  Gate chỉ đọc CSV, không truy vấn lại.
- Dataset đã làm mờ nên có giá trị `<Other>`, NULL, ''. Ghi nhận giới hạn này, không che giấu.

## 5. Phong cách sản phẩm đầu ra

- Tài liệu viết tiếng Việt, giữ thuật ngữ tiếng Anh (DAU, retention, funnel, guardrail, North Star Metric...).
- Ngắn gọn, có số liệu, mỗi nhận định có bằng chứng (đường dẫn file data + biểu đồ).
- Python: script chạy được, chú thích ngắn trong code. Biểu đồ PNG bằng matplotlib, dashboard HTML bằng Plotly (`include_plotlyjs="cdn"`).
- Nếu cần thư viện mới, thêm vào `requirements.txt` và commit.
- Chạy script phân tích bằng Python trong `.venv` (`.venv/bin/python`, Windows: `.venv\Scripts\python`) nếu `python` báo thiếu thư viện.

## 6. Khi kết thúc

Sau khi T08 PASS, chạy `python scripts/task.py verify-all` ở foreground. Kết quả mong đợi: dòng
`RESULT: ALL 9 TASKS PASSED` và `git status --porcelain` rỗng. Sau đó tóm tắt ngắn cho người dùng.
