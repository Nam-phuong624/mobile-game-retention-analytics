#!/usr/bin/env python3
"""Bộ điều phối task có cổng kiểm định. FILE ĐƯỢC BẢO VỆ - KHÔNG SỬA.

Lệnh:
  python scripts/task.py status
  python scripts/task.py start Txx
  python scripts/task.py gate Txx
  python scripts/task.py verify-all
"""
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from gates.checks import CHECKS  # noqa: E402

STATE = ROOT / "tasks" / "state.json"
TASKS = [f"T0{i}" for i in range(9)]
MIN_WORK_COMMITS = {t: (1 if t == "T00" else 2) for t in TASKS}
PROTECTED = ["gates", "scripts/task.py", ".githooks", "tasks/TASKS.md", "CLAUDE.md", "GOAL.md", ".claude"]


# ---------- git ----------
def git(*args, check=True):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} lỗi: {r.stderr.strip()}")
    return r.stdout


def tree_clean():
    return git("status", "--porcelain").strip() == ""


def commits(fmt="%H%x09%s", *paths):
    out = git("log", f"--format={fmt}", "--", *paths) if paths else git("log", f"--format={fmt}")
    return [ln for ln in out.splitlines() if ln.strip()]


def integrity_errors():
    """Đường dẫn bảo vệ chỉ được thay đổi trong commit [SETUP] và không có thay đổi chưa commit."""
    errs = []
    for ln in commits("%h%x09%s", *PROTECTED):
        h, subj = ln.split("\t", 1)
        if not subj.startswith("[SETUP]"):
            errs.append(f"File được bảo vệ bị sửa trong commit {h}: {subj}")
    dirty = git("status", "--porcelain", "--", *PROTECTED).strip()
    if dirty:
        errs.append(f"File được bảo vệ đang bị sửa (chưa commit):\n{dirty}")
    return errs


def task_commit_errors(t):
    """Mọi commit từ '[t] start' đến nay phải mang tiền tố [t]; đủ số commit công việc."""
    subjects = [ln.split("\t", 1)[1] for ln in commits()]  # mới nhất trước
    start_idx = next((i for i, s in enumerate(subjects) if s == f"[{t}] start"), None)
    if start_idx is None:
        return [f"Không tìm thấy commit '[{t}] start'"]
    window = subjects[:start_idx]
    gate_idx = next((i for i, s in enumerate(window) if s == f"[{t}] gate passed"), None)
    if gate_idx is not None:
        window = window[gate_idx + 1:]
    errs = [f"Commit sai tiền tố trong {t}: '{s}'" for s in window if not s.startswith(f"[{t}] ")]
    work = [s for s in window if s.startswith(f"[{t}] ")]
    if len(work) < MIN_WORK_COMMITS[t]:
        errs.append(f"{t} cần ≥ {MIN_WORK_COMMITS[t]} commit công việc (đang có {len(work)})")
    return errs


# ---------- state ----------
def load():
    return json.loads(STATE.read_text(encoding="utf-8"))


def save(s):
    STATE.write_text(json.dumps(s, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def now():
    return dt.datetime.now().isoformat(timespec="seconds")


def run_check(t):
    try:
        return CHECKS[t](ROOT)
    except Exception as ex:  # noqa: BLE001
        return [f"Gate {t} gặp lỗi khi chạy: {type(ex).__name__}: {ex}"]


def fail(msg, errs=()):
    print(msg)
    for x in errs:
        print(f"  - {x}")
    sys.exit(1)


# ---------- lệnh ----------
def cmd_status():
    s = load()
    print(f"Task hiện tại: {s['current'] or '(chưa bắt đầu)'}")
    for t in TASKS:
        info = s["tasks"][t]
        print(f"  {t}: {info['status']:<12} {info.get('passed_at') or ''}")
    nxt = next((t for t in TASKS if s["tasks"][t]["status"] != "passed"), None)
    if nxt is None:
        print("Mọi task đã PASS. Chạy: python scripts/task.py verify-all")
    elif s["tasks"][nxt]["status"] == "pending":
        print(f"Bước tiếp theo: python scripts/task.py start {nxt}")
    else:
        print(f"Bước tiếp theo: hoàn thành {nxt} rồi chạy python scripts/task.py gate {nxt}")


def cmd_start(t):
    s = load()
    if not tree_clean():
        fail("START FAIL: working tree chưa sạch. Commit thay đổi trước.")
    errs = integrity_errors()
    if errs:
        fail("START FAIL: vi phạm file được bảo vệ.", errs)
    idx = TASKS.index(t)
    for prev in TASKS[:idx]:
        if s["tasks"][prev]["status"] != "passed":
            fail(f"START FAIL: {prev} chưa PASS. Phải hoàn thành và gate {prev} trước.")
        e = run_check(prev)
        if e:
            fail(f"START FAIL: đầu ra của {prev} không còn đạt (có thể bị sửa sau khi PASS).", e)
    if s["tasks"][t]["status"] == "passed":
        fail(f"START FAIL: {t} đã PASS trước đó.")
    if s["current"] and s["current"] != t and s["tasks"][s["current"]]["status"] != "passed":
        fail(f"START FAIL: {s['current']} đang làm dở.")
    if s["tasks"][t]["status"] == "in_progress":
        print(f"{t} đã ở trạng thái in_progress. Tiếp tục làm và chạy gate {t}.")
        return
    s["current"] = t
    s["tasks"][t].update(status="in_progress", started_at=now())
    save(s)
    git("add", "tasks/state.json")
    git("commit", "-m", f"[{t}] start")
    print(f"START OK: {t}. Đọc đặc tả {t} trong tasks/TASKS.md và bắt đầu.")


def cmd_gate(t):
    s = load()
    if s["current"] != t or s["tasks"][t]["status"] != "in_progress":
        fail(f"GATE {t}: FAIL\n  - {t} không phải task đang làm. Chạy: python scripts/task.py status")
    errs = []
    if not tree_clean():
        errs.append("Working tree chưa sạch: commit mọi thay đổi trước khi gate")
    errs += integrity_errors()
    errs += task_commit_errors(t)
    errs += run_check(t)
    log_dir = ROOT / ".gate_logs"
    log_dir.mkdir(exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    body = "\n".join([f"GATE {t} @ {now()}", "PASS" if not errs else "FAIL", *[f"- {x}" for x in errs]])
    (log_dir / f"{t}_{stamp}.log").write_text(body + "\n", encoding="utf-8")
    if errs:
        fail(f"GATE {t}: FAIL ({len(errs)} lỗi). Sửa, commit, rồi chạy lại gate.", errs)
    out = ROOT / "logs" / "gates" / f"{t}.log"
    out.write_text(body + "\n", encoding="utf-8")
    s["tasks"][t].update(status="passed", passed_at=now())
    save(s)
    git("add", "tasks/state.json", str(out.relative_to(ROOT)))
    git("commit", "-m", f"[{t}] gate passed")
    nxt = TASKS[TASKS.index(t) + 1] if t != TASKS[-1] else None
    print(f"GATE {t}: PASS")
    print(f"Bước tiếp theo: python scripts/task.py start {nxt}" if nxt else
          "Bước tiếp theo: python scripts/task.py verify-all")


def cmd_verify_all():
    s = load()
    errs = []
    if not tree_clean():
        errs.append("Working tree chưa sạch")
    errs += integrity_errors()
    subjects = {ln.split("\t", 1)[1] for ln in commits()}
    for t in TASKS:
        if s["tasks"][t]["status"] != "passed":
            errs.append(f"{t} chưa PASS")
        if f"[{t}] gate passed" not in subjects:
            errs.append(f"Không có commit '[{t}] gate passed'")
        errs += [f"{t}: {x}" for x in run_check(t)]
    if errs:
        fail(f"RESULT: FAIL ({len(errs)} lỗi)", errs)
    print(f"RESULT: ALL {len(TASKS)} TASKS PASSED")


def main(argv):
    if len(argv) < 2 or argv[1] not in ("status", "start", "gate", "verify-all"):
        print(__doc__)
        sys.exit(2)
    if argv[1] in ("start", "gate"):
        if len(argv) < 3 or argv[2] not in TASKS:
            fail(f"Cần mã task hợp lệ: {', '.join(TASKS)}")
        {"start": cmd_start, "gate": cmd_gate}[argv[1]](argv[2])
    elif argv[1] == "status":
        cmd_status()
    else:
        cmd_verify_all()


if __name__ == "__main__":
    main(sys.argv)
