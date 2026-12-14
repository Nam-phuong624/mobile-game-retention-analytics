#!/usr/bin/env python3
"""Chuẩn bị môi trường cho dự án (chạy 1 lần, trước khi mở Claude Code).

  python bootstrap.py              # tạo .venv, cài thư viện, khởi tạo git + hooks, commit [SETUP]
  python bootstrap.py --check-bq   # thêm: kiểm tra kết nối BigQuery (dry run, không tốn phí)
  python bootstrap.py --skip-install
"""
import os
import platform
import re
import shutil
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
IS_WIN = platform.system() == "Windows"
VENV_PY = ROOT / ".venv" / ("Scripts/python.exe" if IS_WIN else "bin/python")


def run(cmd, check=True, **kw):
    return subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, check=check, **kw)


def step(msg):
    print(f"\n==> {msg}")


def die(msg):
    print(f"LỖI: {msg}")
    sys.exit(1)


def main():
    args = set(sys.argv[1:])

    step("Kiểm tra Python, git, Claude Code")
    if sys.version_info < (3, 10):
        die("Cần Python 3.10 trở lên.")
    if not shutil.which("git"):
        die("Chưa cài git.")
    name = run(["git", "config", "user.name"], check=False).stdout.strip()
    email = run(["git", "config", "user.email"], check=False).stdout.strip()
    if not (name and email):
        die('Chưa cấu hình git. Chạy: git config --global user.name "Tên" && git config --global user.email "email"')
    claude = shutil.which("claude")
    if not claude:
        print("  Cảnh báo: chưa thấy lệnh 'claude' (Claude Code). Cài trước khi chạy /goal.")
    else:
        v = run([claude, "--version"], check=False).stdout
        m = re.search(r"(\d+)\.(\d+)\.(\d+)", v)
        if m and tuple(map(int, m.groups())) < (2, 1, 139):
            print(f"  Cảnh báo: Claude Code {m.group(0)} cũ hơn 2.1.139, /goal chưa có. Hãy cập nhật.")
        else:
            print(f"  Claude Code: {v.strip()}")

    if "--skip-install" not in args:
        step("Tạo môi trường ảo .venv và cài thư viện")
        if not VENV_PY.exists():
            venv.EnvBuilder(with_pip=True).create(ROOT / ".venv")
        r = subprocess.run([str(VENV_PY), "-m", "pip", "install", "-q", "-r", "requirements.txt"], cwd=ROOT)
        if r.returncode != 0:
            die("Cài thư viện thất bại.")

    step("Tạo file .env")
    env = ROOT / ".env"
    if not env.exists():
        shutil.copy(ROOT / ".env.example", env)
        print("  Đã tạo .env từ .env.example. Hãy điền BQ_PROJECT.")
    else:
        print("  .env đã có.")

    step("Khởi tạo git và hooks")
    if not (ROOT / ".git").exists():
        run(["git", "init", "-q"])
    run(["git", "config", "core.hooksPath", ".githooks"])
    if not IS_WIN:
        for h in (ROOT / ".githooks").glob("*"):
            if h.suffix != ".py":
                h.chmod(0o755)
    if run(["git", "rev-parse", "--verify", "HEAD"], check=False).returncode != 0:
        run(["git", "add", "-A"])
        r = run(["git", "commit", "-q", "-m", "[SETUP] khởi tạo khung dự án"], check=False)
        if r.returncode != 0:
            die(f"Commit [SETUP] thất bại:\n{r.stdout}{r.stderr}")
        print("  Đã tạo commit [SETUP].")
    else:
        print("  Repo đã có commit, bỏ qua.")

    if "--check-bq" in args:
        step("Kiểm tra kết nối BigQuery (dry run)")
        r = subprocess.run([str(VENV_PY), "scripts/check_bq.py"], cwd=ROOT)
        if r.returncode != 0:
            die("Chưa kết nối được BigQuery. Xem README_SETUP.md, mục 2.")

    act = r".venv\Scripts\activate" if IS_WIN else "source .venv/bin/activate"
    print(f"""
==> Xong. Bước tiếp theo:
  1. {act}
  2. claude            (mở Claude Code trong thư mục này, bật auto mode nếu tài khoản có)
  3. Dán dòng /goal trong GOAL.md
""")


if __name__ == "__main__":
    os.chdir(ROOT)
    main()
