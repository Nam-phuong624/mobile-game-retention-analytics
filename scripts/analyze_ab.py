"""Phân tích A/B test theo đúng quy tắc trong docs/06_ab_test_plan.md.

Chạy: python scripts/analyze_ab.py   (mặc định đọc dữ liệu MÔ PHỎNG data/SIM_ab_users.csv)
Đầu ra:
  data/SIM_ab_results.csv       chênh lệch, khoảng tin cậy 95%, p-value theo từng mốc
  data/SIM_ab_decision.json     kiểm tra lệch mẫu và quyết định theo quy tắc
  reports/figures/SIM_ab_effects.png
"""
import csv
import json
import math
from pathlib import Path
from statistics import NormalDist

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
STAGE1_DAY = 28
Z = NormalDist().inv_cdf(0.975)
METRICS = {
    "day0_win": "Thắng ≥ 1 ván ở ngày cài",
    "d1": "D1 retention",
    "removed_7d": "Gỡ app 7 ngày (Android)",
    "crashed_7d": "Crash 7 ngày (Android)",
}
STAGES = [("Mốc 1 (ngày 28)", STAGE1_DAY, "day0_win"), ("Mốc 2 (ngày 84)", 10**9, "d1")]


def compare(x_c, n_c, x_t, n_t):
    p_c, p_t = x_c / n_c, x_t / n_t
    diff = p_t - p_c
    se = math.sqrt(p_c * (1 - p_c) / n_c + p_t * (1 - p_t) / n_t)
    pooled = (x_c + x_t) / (n_c + n_t)
    se0 = math.sqrt(pooled * (1 - pooled) * (1 / n_c + 1 / n_t))
    p_value = 2 * (1 - NormalDist().cdf(abs(diff) / se0)) if se0 else 1.0
    return {"rate_control": p_c, "rate_treatment": p_t, "diff": diff,
            "ci_low": diff - Z * se, "ci_high": diff + Z * se, "p_value": p_value}


def srm_p_value(n_c, n_t):
    """Chi-square 1 bậc tự do cho tỷ lệ chia 50/50."""
    chi2 = (n_c - n_t) ** 2 / (n_c + n_t)
    return math.erfc(math.sqrt(chi2 / 2))


def arms(users):
    return ([u for u in users if u["variant"] == "control"],
            [u for u in users if u["variant"] == "treatment"])


def analyse_stage(users, name, max_day, primary):
    window = [u for u in users if int(u["enroll_day"]) <= max_day]
    control, treatment = arms(window)
    started = [u for u in window if u["started_first_game"] == "1"]
    start_check = compare(sum(u["started_first_game"] == "1" for u in control), len(control),
                          sum(u["started_first_game"] == "1" for u in treatment), len(treatment))
    checks = {"srm_p_value": round(srm_p_value(len(control), len(treatment)), 4),
              "start_rate_p_value": round(start_check["p_value"], 4),
              "users_control": len(control), "users_treatment": len(treatment)}
    rows = []
    # Guardrail đo trong 7 ngày: ở mốc 1 chỉ tính user vào trước ngày (mốc - 7).
    # Mốc 2 được đọc sau khi chờ đủ 7 ngày cho cohort cuối.
    guard_max_day = max_day - 7 if max_day == STAGE1_DAY else max_day
    for metric in (primary, "removed_7d", "crashed_7d"):
        eligible = started if metric == primary else [u for u in started if int(u["enroll_day"]) <= guard_max_day]
        c, t = arms([u for u in eligible if u[metric] != ""])
        stats = compare(sum(int(u[metric]) for u in c), len(c), sum(int(u[metric]) for u in t), len(t))
        rows.append({"is_simulated": 1, "stage": name, "metric": metric,
                     "role": "chính" if metric == primary else "guardrail",
                     "n_control": len(c), "n_treatment": len(t),
                     **{k: round(v, 4) for k, v in stats.items()}})
    return rows, checks


def decide(rows, checks, primary):
    by = {r["metric"]: r for r in rows}
    # Quy tắc ở mốc đọc: vi phạm khi mức hại có ý nghĩa (cả khoảng tin cậy 95% nằm trên 0).
    violations = [label for metric, label in (("removed_7d", "gỡ app"), ("crashed_7d", "crash"))
                  if by[metric]["ci_low"] > 0]
    main = by[primary]
    if checks["srm_p_value"] < 0.001 or checks["start_rate_p_value"] < 0.01:
        verdict = "Không đọc kết quả: phân nhóm lỗi"
    elif violations:
        verdict = "Tắt hoặc xem lại: guardrail vi phạm"
    elif primary == "day0_win":
        verdict = "Chạy tiếp đến mốc 2" if main["ci_low"] > 0 else "Sửa thiết kế: can thiệp chưa hoạt động"
    elif main["ci_low"] > 0:
        verdict = "Phát hành 100%"
    elif main["ci_high"] < 0:
        verdict = "Tắt: D1 giảm"
    else:
        verdict = "Không kết luận được"
    return {"verdict": verdict, "guardrail_violations": violations}


def plot(results):
    fig, axes = plt.subplots(2, 1, figsize=(9, 5.2), sharex=True)
    for ax, (name, _, _) in zip(axes, STAGES):
        rows = [r for r in results if r["stage"] == name]
        for y, r in enumerate(rows):
            color = "#257de0" if r["role"] == "chính" else "#666666"
            ax.plot([r["ci_low"] * 100, r["ci_high"] * 100], [y, y], color=color, linewidth=2)
            ax.plot(r["diff"] * 100, y, "o", color=color, markersize=8)
            ax.text(r["ci_high"] * 100 + 0.4, y, f"{r['diff'] * 100:+.1f}".replace(".", ","), va="center", fontsize=9)
        ax.axvline(0, color="#191919", linewidth=1)
        ax.set_yticks(range(len(rows)), [METRICS[r["metric"]] for r in rows])
        ax.set_ylim(len(rows) - 0.5, -0.5)
        ax.set_title(name, loc="left", fontsize=10, fontweight="bold")
        ax.grid(axis="x", color="#e7e7e7")
        ax.spines[["top", "right"]].set_visible(False)
    axes[1].set_xlabel("Nhóm thử − đối chứng (điểm %), khoảng tin cậy 95%")
    fig.suptitle("MÔ PHỎNG, không phải kết quả thật: chênh lệch giữa hai nhóm", x=0.01, ha="left",
                 fontweight="bold")
    fig.text(0.62, 0.45, "MÔ PHỎNG", fontsize=52, color="#000000", alpha=0.08, rotation=20,
             ha="center", va="center")
    fig.text(0.01, 0.015, "Nguồn: data/SIM_ab_results.csv. Dữ liệu giả sinh bởi scripts/simulate_ab.py.",
             fontsize=8, color="#666666")
    fig.tight_layout(rect=(0, 0.04, 1, 0.97))
    fig.savefig(ROOT / "reports" / "figures" / "SIM_ab_effects.png", dpi=150)
    plt.close(fig)


def main():
    with (DATA / "SIM_ab_users.csv").open(encoding="utf-8", newline="") as f:
        users = list(csv.DictReader(f))
    results, decisions = [], {"note": "MÔ PHỎNG - không phải kết quả thử nghiệm", "stages": {}}
    for name, max_day, primary in STAGES:
        rows, checks = analyse_stage(users, name, max_day, primary)
        results += rows
        decisions["stages"][name] = {**checks, **decide(rows, checks, primary)}
    with (DATA / "SIM_ab_results.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(results)
    (DATA / "SIM_ab_decision.json").write_text(json.dumps(decisions, ensure_ascii=False, indent=2) + "\n",
                                               encoding="utf-8")
    plot(results)
    print(json.dumps(decisions, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
