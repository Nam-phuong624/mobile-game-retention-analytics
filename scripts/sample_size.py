"""Tính cỡ mẫu cho A/B test D1 retention (kiểm định 2 phía, 2 tỷ lệ).

Chạy: python scripts/sample_size.py
Baseline và lượng user mới mỗi ngày đọc từ data/T03_ab_baseline.csv.
Kết quả: data/T06_sample_size.json
"""
import csv
import json
import math
from datetime import date
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parent.parent
SOURCE = "data/T03_ab_baseline.csv"
OUT = ROOT / "data" / "T06_sample_size.json"

# Giai đoạn gần nhất có đủ tháng (xem docs/04_insights.md, Insight 2).
WINDOW_START, WINDOW_END = "2018-08-01", "2018-09-30"
MDE_ABS = 0.04
ALPHA, POWER = 0.05, 0.80
SENSITIVITY_MDE = [0.02, 0.03, 0.04, 0.05]


def n_per_variant(baseline, mde, alpha, power):
    p1, p2 = baseline, baseline + mde
    pbar = (p1 + p2) / 2
    za = NormalDist().inv_cdf(1 - alpha / 2)
    zb = NormalDist().inv_cdf(power)
    top = za * math.sqrt(2 * pbar * (1 - pbar)) + zb * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))
    return math.ceil(top**2 / mde**2)


def load_window():
    with (ROOT / SOURCE).open(encoding="utf-8", newline="") as f:
        return [r for r in csv.DictReader(f)
                if WINDOW_START <= r["cohort_date"] <= WINDOW_END and r["d1_retention"]]


def main():
    rows = load_window()
    users = sum(int(r["cohort_size"]) for r in rows)
    baseline = sum(int(r["cohort_size"]) * float(r["d1_retention"]) for r in rows) / users
    # Chia cho số ngày theo lịch để ngày không có user mới vẫn được tính.
    calendar_days = (date.fromisoformat(WINDOW_END) - date.fromisoformat(WINDOW_START)).days + 1
    daily = users / calendar_days
    baseline, daily = round(baseline, 4), round(daily, 2)

    def plan(mde):
        n = n_per_variant(baseline, mde, ALPHA, POWER)
        return {"mde_abs": mde, "n_per_variant": n, "days_needed": math.ceil(2 * n / daily)}

    main_plan = plan(MDE_ABS)
    result = {
        "metric": "D1 retention của user mới (loại event hệ thống)",
        "baseline": baseline,
        "baseline_source": SOURCE,
        "baseline_window": f"{WINDOW_START}..{WINDOW_END}",
        "baseline_users": users,
        "mde_abs": MDE_ABS,
        "alpha": ALPHA,
        "power": POWER,
        "n_per_variant": main_plan["n_per_variant"],
        "daily_eligible_users": daily,
        "days_needed": main_plan["days_needed"],
        "sensitivity": [plan(m) for m in SENSITIVITY_MDE],
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
