"""Tính cỡ mẫu cho A/B test hai giai đoạn (kiểm định 2 phía, 2 tỷ lệ).

Giai đoạn 1: tỷ lệ thắng >= 1 ván ở ngày cài (kiểm tra cơ chế).
Giai đoạn 2: D1 retention, chỉ chạy nếu giai đoạn 1 đạt.
Đối tượng cả hai: user mới có bắt đầu ít nhất 1 ván ở ngày cài.

Chạy: python scripts/sample_size.py
Đầu vào: data/T03_ab_baseline.csv. Kết quả: data/T06_sample_size.json
(các khóa ở cấp ngoài cùng là của giai đoạn 1; giai đoạn 2 nằm trong "phase2").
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
ALPHA, POWER = 0.05, 0.80
PHASE1_MDE, PHASE1_SENSITIVITY = 0.08, [0.05, 0.08, 0.10]
PHASE2_MDE, PHASE2_SENSITIVITY = 0.04, [0.02, 0.03, 0.04, 0.05]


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
                if WINDOW_START <= r["cohort_date"] <= WINDOW_END and r["d1_starters"]]


def main():
    rows = load_window()
    starters = sum(int(r["starters"]) for r in rows)
    winners = sum(int(r["day0_winners"]) for r in rows)
    d1 = sum(int(r["starters"]) * float(r["d1_starters"]) for r in rows) / starters
    # Chia cho số ngày theo lịch để ngày không có user mới vẫn được tính.
    calendar_days = (date.fromisoformat(WINDOW_END) - date.fromisoformat(WINDOW_START)).days + 1
    daily = round(starters / calendar_days, 2)
    win_rate, d1 = round(winners / starters, 4), round(d1, 4)

    def plan(baseline, mde):
        n = n_per_variant(baseline, mde, ALPHA, POWER)
        return {"mde_abs": mde, "n_per_variant": n, "days_needed": math.ceil(2 * n / daily)}

    phase1 = plan(win_rate, PHASE1_MDE)
    phase2 = plan(d1, PHASE2_MDE)
    result = {
        "metric": "Tỷ lệ thắng >= 1 ván ở ngày cài, trên user mới có bắt đầu ván (giai đoạn 1)",
        "baseline": win_rate,
        "baseline_source": SOURCE,
        "baseline_window": f"{WINDOW_START}..{WINDOW_END}",
        "baseline_users": starters,
        "mde_abs": PHASE1_MDE,
        "alpha": ALPHA,
        "power": POWER,
        "n_per_variant": phase1["n_per_variant"],
        "daily_eligible_users": daily,
        "days_needed": phase1["days_needed"],
        "sensitivity": [plan(win_rate, m) for m in PHASE1_SENSITIVITY],
        "phase2": {
            "metric": "D1 retention (loại event hệ thống), cùng đối tượng",
            "baseline": d1,
            **phase2,
            "sensitivity": [plan(d1, m) for m in PHASE2_SENSITIVITY],
        },
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
