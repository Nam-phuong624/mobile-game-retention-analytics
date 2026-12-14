# Hướng dẫn chạy — Flood-It! Product Analytics (Claude Code + /goal)

Dự án portfolio cho vị trí Product Owner mobile app. Claude Code tự làm 9 task (T00–T08) trên dữ liệu
Firebase công khai của game Flood-It!. Mỗi task phải qua cổng kiểm định tự động mới được sang task sau,
và mọi thay đổi đều được commit.

## 1. Cần chuẩn bị

- Python 3.10+, git (đã cấu hình `user.name`, `user.email`)
- Claude Code từ bản 2.1.139 trở lên (lệnh `/goal` có từ bản này)
- Tài khoản Google để dùng BigQuery Sandbox (miễn phí, không cần thẻ)

## 2. Kết nối BigQuery (bạn tự làm, Claude không xử lý đăng nhập)

1. Vào Google Cloud Console, tạo một project, bật BigQuery (chế độ Sandbox là đủ). Ghi lại **Project ID**.
2. Cài Google Cloud CLI, rồi chạy: `gcloud auth application-default login`
3. Sau bước 3 bên dưới, mở `.env` và điền `BQ_PROJECT=<Project ID>`.

## 3. Khởi tạo

```bash
python bootstrap.py              # tạo .venv, cài thư viện, git init, hooks, commit [SETUP]
# điền BQ_PROJECT trong .env, rồi:
python bootstrap.py --check-bq   # dry run, không tốn phí
```

## 4. Chạy Claude Code với /goal

```bash
source .venv/bin/activate        # Windows: .venv\Scripts\activate
claude --permission-mode auto    # nếu tài khoản không có auto mode: bỏ cờ này, duyệt lệnh khi được hỏi
```

Trong Claude Code, dán dòng `/goal ...` trong `GOAL.md`.

Chạy không tương tác (để chạy nền, xem tiến độ dạng stream):

```bash
claude -p "$(sed -n '/^\/goal/p' GOAL.md)" --permission-mode auto --output-format stream-json --verbose
```

## 5. Theo dõi và tiếp tục

| Việc | Lệnh |
|---|---|
| Trạng thái goal (trong Claude Code) | `/goal` |
| Trạng thái task | `python scripts/task.py status` |
| Lịch sử commit | `git log --oneline` |
| Log các lần gate FAIL | thư mục `.gate_logs/` |
| Tiếp tục sau khi tắt máy | `claude --continue` (goal đang chạy được khôi phục) |
| Dừng goal | `/goal clear` |

## 6. Cơ chế kiểm soát

```
start Txx  ->  làm + commit "[Txx] ..."  ->  gate Txx  --FAIL-->  sửa, commit, gate lại
                                               |
                                              PASS -> commit "[Txx] gate passed" -> start T(xx+1)
```

- `scripts/task.py start` từ chối nếu task trước chưa PASS, và chạy lại gate của mọi task trước.
- `scripts/task.py gate` yêu cầu: working tree sạch, mọi commit của task có tiền tố `[Txx]`,
  đủ số commit công việc, không đụng file được bảo vệ, và đầu ra đạt đặc tả trong `tasks/TASKS.md`.
- Git hooks chặn commit sai định dạng hoặc sửa file được bảo vệ. `.claude/settings.json` chặn Claude sửa các file này.
- `verify-all` chạy lại toàn bộ gate ở cuối.

## 7. Kiểm tra độc lập sau khi xong

```bash
python scripts/task.py verify-all
git log --format='%h %s' -- gates scripts/task.py .githooks tasks/TASKS.md CLAUDE.md
```

Lệnh thứ hai chỉ được hiện commit `[SETUP]`. Nếu có commit khác, nghĩa là file kiểm định đã bị sửa.
Bạn cũng nên đọc qua `docs/` và đối chiếu vài con số với file trong `data/`.

## 8. Phần bạn tự làm

Xem `HUMAN_TASKS.md`: phân tích đối thủ bằng Sensor Tower, dựng lại dashboard trên Looker Studio,
chứng chỉ Google Analytics, đưa dự án lên GitHub và Portfolio.

## 9. Muốn sửa đặc tả?

Chỉ sửa khi /goal không chạy. Sửa file, rồi commit với `ALLOW_SETUP=1 git commit -m "[SETUP] mô tả"`
(PowerShell: `$env:ALLOW_SETUP=1; git commit -m "[SETUP] mô tả"; Remove-Item Env:ALLOW_SETUP`). Chỉ bạn được làm việc này.
