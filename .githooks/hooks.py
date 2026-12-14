"""Git hooks cho dự án. FILE ĐƯỢC BẢO VỆ - KHÔNG SỬA.

- pre-commit: chặn commit chạm vào file được bảo vệ (trừ commit [SETUP] của người dùng).
- commit-msg: bắt buộc message dạng "[Txx] mô tả", Txx trùng task hiện tại trong tasks/state.json.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROTECTED = ("gates/", "scripts/task.py", ".githooks/", "tasks/TASKS.md", "CLAUDE.md", "GOAL.md", ".claude/")


def has_head():
    return subprocess.run(["git", "rev-parse", "--verify", "HEAD"], cwd=ROOT,
                          capture_output=True).returncode == 0


def staged():
    out = subprocess.run(["git", "diff", "--cached", "--name-only"], cwd=ROOT,
                         capture_output=True, text=True).stdout
    return [f for f in out.splitlines() if f]


def setup_allowed():
    return not has_head() or os.environ.get("ALLOW_SETUP") == "1"


def touched_protected():
    return [f for f in staged() if f.startswith(PROTECTED) or f in PROTECTED]


def pre_commit():
    bad = touched_protected()
    if bad and not setup_allowed():
        print("COMMIT BỊ CHẶN: không được sửa file được bảo vệ:", *bad, sep="\n  ")
        return 1
    return 0


def commit_msg(path):
    first = Path(path).read_text(encoding="utf-8").splitlines()[0].strip() if Path(path).stat().st_size else ""
    m = re.match(r"^\[(SETUP|T0[0-8])\] \S", first)
    if not m:
        print(f"COMMIT BỊ CHẶN: message phải dạng '[Txx] mô tả'. Nhận được: '{first}'")
        return 1
    tag = m.group(1)
    if tag == "SETUP":
        if not setup_allowed():
            print("COMMIT BỊ CHẶN: [SETUP] chỉ dành cho người dùng (ALLOW_SETUP=1).")
            return 1
        return 0
    if touched_protected():
        print("COMMIT BỊ CHẶN: commit [Txx] không được chứa file được bảo vệ.")
        return 1
    current = json.loads((ROOT / "tasks/state.json").read_text(encoding="utf-8")).get("current")
    if tag != current:
        print(f"COMMIT BỊ CHẶN: task hiện tại là {current}, message lại dùng [{tag}]. "
              f"Chạy 'python scripts/task.py status'.")
        return 1
    return 0


if __name__ == "__main__":
    if sys.argv[1] == "pre-commit":
        sys.exit(pre_commit())
    sys.exit(commit_msg(sys.argv[2]))
