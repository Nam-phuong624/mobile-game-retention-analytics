# Điều kiện /goal

Dán nguyên dòng dưới đây vào Claude Code (một dòng, bắt đầu bằng `/goal`):

```text
/goal Hoàn thành lần lượt T00 đến T08 theo tasks/TASKS.md và đúng quy trình trong CLAUDE.md (start -> làm -> commit mỗi thay đổi với message [Txx] -> gate PASS mới sang task sau). Điều kiện đạt: ở lượt cuối, kết quả lệnh `python scripts/task.py verify-all` được in ra trong hội thoại và có dòng `RESULT: ALL 9 TASKS PASSED`, đồng thời `git status --porcelain` được in ra và rỗng. Ràng buộc: không sửa gates/, scripts/task.py, .githooks/, tasks/TASKS.md, CLAUDE.md, GOAL.md, .claude/; không bịa số liệu; không dùng --no-verify. Nếu gặp lỗi xác thực BigQuery hoặc thiếu BQ_PROJECT thì ghi BLOCKED.md, commit và coi điều kiện là không thể đạt. Dừng sau tối đa 150 lượt.
```

Ghi chú:
- Bộ đánh giá của `/goal` chỉ đọc hội thoại, không tự chạy lệnh. Vì vậy điều kiện yêu cầu Claude in kết quả `verify-all` và `git status`.
- Sau khi goal báo đạt, bạn nên tự chạy lại `python scripts/task.py verify-all` để kiểm tra độc lập.
