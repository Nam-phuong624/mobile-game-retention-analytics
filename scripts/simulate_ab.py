"""MÔ PHỎNG: sinh dữ liệu A/B test GIẢ cho kế hoạch ở docs/06_ab_test_plan.md.

KHÔNG phải kết quả thử nghiệm. Hiệu ứng của nhóm thử là GIẢ ĐỊNH đặt trong ASSUMED_LIFT.
Baseline (tỷ lệ thắng, D1, gỡ app, crash, lượng user mới) đọc từ dữ liệu thật trong data/.

Chạy: python scripts/simulate_ab.py
Đầu ra:
  data/SIM_ab_users.csv         1 dòng / user giả
  data/SIM_ab_assumptions.json  mọi tham số đã dùng
  data/SIM_ab_power.csv         lặp nhiều lần để xem khả năng phát hiện và báo động giả
"""
import csv
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# Seed cố định, chọn trước khi xem kết quả và không đổi sau đó.
SEED = 20261214
ENROLL_DAYS = 84
STAGE1_DAY = 28
REPEATS = 20000
Z_MILESTONE, Z_WEEKLY = 1.959964, 3.0
# Tuần thứ k = đã đủ 7 ngày quan sát cho k tuần tuyển; tuần 3 là mốc 1, tuần 12 là mốc 2.
WEEKS, MILESTONE_WEEKS = 12, [3, 12]

# GIẢ ĐỊNH về tác động thật của can thiệp (tuyệt đối). Không đo được từ dữ liệu.
ASSUMED_LIFT = {
    "day0_win": 0.08,   # đúng bằng MDE giai đoạn 1
    "d1": 0.02,         # ước tính thận trọng trong PRD, nhỏ hơn MDE giai đoạn 2
    "removed_7d": 0.0,
    "crashed_7d": 0.0,
}


def read_csv(name):
    with (DATA / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load_baselines():
    plan = json.loads((DATA / "T06_sample_size.json").read_text(encoding="utf-8"))
    lo, hi = plan["baseline_window"].split("..")
    rows = [r for r in read_csv("T03_ab_baseline.csv") if lo <= r["cohort_date"] <= hi]
    new_users = sum(int(r["cohort_size"]) for r in rows)
    starters = sum(int(r["starters"]) for r in rows)
    platforms = {r["platform"]: int(r["users"]) for r in read_csv("T03_platform_compare.csv")}
    android = next(r for r in read_csv("T03_version_quality.csv")
                   if r["platform"] == "ANDROID" and r["app_version"] == "2.62")
    return {
        "new_users_per_day": round(new_users / (starters / plan["daily_eligible_users"]), 2),
        "start_rate": round(starters / new_users, 4),
        "android_share": round(platforms["ANDROID"] / sum(platforms.values()), 4),
        "day0_win": plan["baseline"],
        "d1": plan["phase2"]["baseline"],
        "removed_7d": float(android["uninstall_rate"]),
        "crashed_7d": float(android["crash_rate"]),
    }, plan


def simulate_users(rng, base):
    users = []
    for day in range(1, ENROLL_DAYS + 1):
        for _ in range(rng.poisson(base["new_users_per_day"])):
            variant = "treatment" if rng.random() < 0.5 else "control"
            platform = "ANDROID" if rng.random() < base["android_share"] else "IOS"
            started = int(rng.random() < base["start_rate"])  # trước ván đầu, hai nhóm như nhau
            row = {"is_simulated": 1, "user_id": f"SIM{len(users) + 1:05d}", "enroll_day": day,
                   "platform": platform, "variant": variant, "started_first_game": started}
            for metric in ("day0_win", "d1", "removed_7d", "crashed_7d"):
                lift = ASSUMED_LIFT[metric] if variant == "treatment" else 0.0
                value = int(rng.random() < base[metric] + lift)
                android_only = metric in ("removed_7d", "crashed_7d")
                if not started or (android_only and platform != "ANDROID"):
                    value = ""
                row[metric] = value
            users.append(row)
    return users


def share_significant(rng, p, lift, n):
    """Tỷ lệ số lần lặp có nhóm thử cao hơn và p < 0,05 (kiểm định z, 2 phía)."""
    a = rng.binomial(n, p, REPEATS) / n
    b = rng.binomial(n, p + lift, REPEATS) / n
    pooled = (a + b) / 2
    z = (b - a) / np.sqrt(pooled * (1 - pooled) * 2 / n)
    return float(np.mean(z > 1.959964))


def z_harm(a, b, n):
    """z của (nhóm thử - đối chứng); dương = nhóm thử có tỷ lệ cao hơn (xấu cho gỡ app, crash)."""
    pooled = (a + b) / 2
    se = np.sqrt(pooled * (1 - pooled) * 2 / n)
    return np.divide(b - a, se, out=np.zeros_like(se), where=se > 0)


def power_table(rng, base, plan, users):
    out = []
    n1, n2 = plan["n_per_variant"], plan["phase2"]["n_per_variant"]
    for metric, n, lifts in [("day0_win", n1, [0.0, 0.05, 0.08]), ("d1", n2, [0.0, 0.02, 0.04])]:
        for lift in lifts:
            out.append({"check": "xác suất thấy tăng có ý nghĩa", "metric": metric, "true_lift": lift,
                        "n_per_variant": n, "probability": round(share_significant(rng, base[metric], lift, n), 4)})
    # Guardrail Android, không có tác động thật: mỗi quy tắc báo động giả bao lâu một lần?
    # Chỉ tính user đã đủ 7 ngày quan sát tại thời điểm đọc.
    for day, full_day in ((STAGE1_DAY, STAGE1_DAY - 7), (ENROLL_DAYS, ENROLL_DAYS)):
        android = sum(1 for u in users if u["enroll_day"] <= full_day and u["crashed_7d"] != "")
        n = android // 2
        # Quy tắc cũ: crash chỉ cần chênh >= 1 điểm; gỡ app cần chênh >= 2 điểm VÀ có ý nghĩa.
        for metric, margin, need_significance, label in [("crashed_7d", 0.01, False, "crash"),
                                                         ("removed_7d", 0.02, True, "gỡ app")]:
            p = base[metric]
            a = rng.binomial(n, p, REPEATS) / n
            b = rng.binomial(n, p, REPEATS) / n
            old = b - a >= margin - 1e-12
            if need_significance:
                old = old & (z_harm(a, b, n) > Z_MILESTONE)
            out.append({"check": f"quy tắc cũ, {label} (ngày {day})", "metric": metric,
                        "true_lift": 0.0, "n_per_variant": n,
                        "probability": round(float(np.mean(old)), 4)})
            out.append({"check": f"quy tắc mới, {label} hại có ý nghĩa (ngày {day})", "metric": metric,
                        "true_lift": 0.0, "n_per_variant": n,
                        "probability": round(float(np.mean(z_harm(a, b, n) > Z_MILESTONE)), 4)})

    # Quy tắc mới cả đợt: xem mỗi tuần với z > 3, hai mốc đọc với z > 1,96.
    weekly = int(plan["daily_eligible_users"] * base["android_share"] * 7 / 2)
    for metric, label in [("crashed_7d", "crash"), ("removed_7d", "gỡ app")]:
        p = base[metric]
        a = np.cumsum(rng.binomial(weekly, p, (REPEATS, WEEKS)), axis=1)
        b = np.cumsum(rng.binomial(weekly, p, (REPEATS, WEEKS)), axis=1)
        n = weekly * np.arange(1, WEEKS + 1)
        z = z_harm(a / n, b / n, n)
        limit = np.where(np.isin(np.arange(1, WEEKS + 1), MILESTONE_WEEKS), Z_MILESTONE, Z_WEEKLY)
        out.append({"check": f"quy tắc mới, {label}: cả đợt {WEEKS} lần xem", "metric": metric,
                    "true_lift": 0.0, "n_per_variant": int(n[-1]),
                    "probability": round(float(np.mean((z > limit).any(axis=1))), 4)})
    return out


def write_csv(name, rows):
    with (DATA / name).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"  data/{name}: {len(rows)} dòng")


def main():
    base, plan = load_baselines()
    rng = np.random.default_rng(SEED)
    users = simulate_users(rng, base)
    write_csv("SIM_ab_users.csv", users)
    write_csv("SIM_ab_power.csv", power_table(rng, base, plan, users))
    info = {"note": "MÔ PHỎNG - không phải kết quả thử nghiệm", "seed": SEED, "enroll_days": ENROLL_DAYS,
            "stage1_day": STAGE1_DAY, "repeats": REPEATS, "baselines_from_real_data": base,
            "assumed_lift": ASSUMED_LIFT}
    (DATA / "SIM_ab_assumptions.json").write_text(json.dumps(info, ensure_ascii=False, indent=2) + "\n",
                                                  encoding="utf-8")


if __name__ == "__main__":
    main()
