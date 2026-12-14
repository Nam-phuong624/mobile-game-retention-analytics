"""Vẽ biểu đồ PNG từ CSV trong data/ vào reports/figures/.

Chạy: python scripts/make_figures.py
Mọi con số trên hình đều đọc từ CSV, không nhập tay.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "reports" / "figures"

# Bảng màu đã kiểm tra cho người mù màu (xanh, cam); xám = phần không nhấn mạnh.
BLUE, ORANGE, GRAY = "#257de0", "#f47230", "#c2c2c2"
INK, INK2, GRID = "#191919", "#666666", "#e7e7e7"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
    "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.edgecolor": GRAY, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "axes.titlesize": 11, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "legend.frameon": False, "savefig.dpi": 150, "figure.facecolor": "white",
})


def num(x):
    return f"{int(x):,}".replace(",", ".")


def pct(x, digits=1):
    return f"{x * 100:.{digits}f}%".replace(".", ",")


def read(name):
    return pd.read_csv(DATA / name)


def save(fig, name, note):
    fig.text(0.01, 0.015, note, fontsize=8, color=INK2)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(OUT / name)
    plt.close(fig)
    print(f"  {name}")


def dau():
    d = read("T03_dau.csv")
    d["event_date"] = pd.to_datetime(d["event_date"])
    wide = d.pivot(index="event_date", columns="platform", values="dau")
    fig, ax = plt.subplots(figsize=(9, 4))
    for platform, color, label in [("ANDROID", BLUE, "Android"), ("IOS", ORANGE, "iOS")]:
        ax.plot(wide.index, wide[platform], color=color, linewidth=0.8, alpha=0.3)
        smooth = wide[platform].rolling(7, min_periods=7).mean()
        ax.plot(wide.index, smooth, color=color, linewidth=2, label=label)
    ax.set_title("DAU theo platform (đường đậm: trung bình 7 ngày)")
    ax.set_ylim(bottom=0)
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper right")
    save(fig, "T04_dau.png", "Nguồn: data/T03_dau.csv")


def day0_wins():
    d = read("T03_activation_retention.csv")
    d = d[d.segment_type == "day0_wins"].sort_values("segment")
    labels = [f"{s.split('. ', 1)[1]}\n(n = {num(n)})" for s, n in zip(d.segment, d.users)]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    for ax, col, title in [(axes[0], "d1_retention", "D1 retention"), (axes[1], "d7_retention", "D7 retention")]:
        ax.barh(labels, d[col], color=BLUE, height=0.6)
        for y, v in enumerate(d[col]):
            ax.text(v, y, " " + pct(v), va="center", fontsize=9)
        ax.set_title(title)
        ax.set_xlim(0, d[col].max() * 1.25)
        ax.xaxis.set_major_formatter(lambda v, _: pct(v, 0))
        ax.grid(axis="y", visible=False)
    axes[0].invert_yaxis()
    fig.suptitle("Retention của user mới theo số ván thắng ở ngày cài", x=0.01, ha="left", fontweight="bold")
    save(fig, "T04_day0_wins_retention.png",
         "Nguồn: data/T03_activation_retention.csv. n = tổng user mới của nhóm. Tương quan, không phải nhân quả.")


def wins_controlled():
    d = read("T04_wins_controlled.csv")
    wide = d.pivot(index="games_bucket", columns="won_day0", values="d1_retention")
    counts = d.pivot(index="games_bucket", columns="won_day0", values="d1_eligible_users")
    x = range(len(wide))
    fig, ax = plt.subplots(figsize=(9, 4))
    for offset, col, color in [(-0.2, "Không thắng", ORANGE), (0.2, "Có thắng", BLUE)]:
        ax.bar([i + offset for i in x], wide[col], width=0.38, color=color, label=col)
        for i, (v, n) in enumerate(zip(wide[col], counts[col])):
            ax.text(i + offset, v + 0.006, f"{pct(v)}\nn={num(n)}", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(list(x), [s.split(". ", 1)[1] + " ở ngày cài" for s in wide.index])
    ax.set_ylim(0, wide.max().max() * 1.3)
    ax.yaxis.set_major_formatter(lambda v, _: pct(v, 0))
    ax.grid(axis="x", visible=False)
    ax.set_title("D1 retention: cùng số ván chơi, có thắng so với không thắng")
    ax.legend(loc="upper left")
    save(fig, "T04_wins_controlled.png", "Nguồn: data/T04_wins_controlled.csv. Tương quan, không phải nhân quả.")


def retention_trend():
    d = read("T03_retention_cohort.csv").dropna(subset=["d1_retention"])
    d["month"] = d.cohort_date.str[:7]
    d["returned"] = d.d1_retention * d.cohort_size
    g = d.groupby("month")[["returned", "cohort_size"]].sum()
    rate = g.returned / g.cohort_size
    labels = [f"{m[5:]}/{m[:4]}\n(n = {num(n)})" for m, n in zip(g.index, g.cohort_size)]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(labels, rate, color=BLUE, width=0.6)
    for i, v in enumerate(rate):
        ax.text(i, v, pct(v), ha="center", va="bottom", fontsize=9)
    ax.set_ylim(0, rate.max() * 1.2)
    ax.yaxis.set_major_formatter(lambda v, _: pct(v, 0))
    ax.grid(axis="x", visible=False)
    ax.set_title("D1 retention của user mới theo tháng cài")
    save(fig, "T04_retention_trend.png",
         "Nguồn: data/T03_retention_cohort.csv (trung bình theo cỡ cohort). Tháng 10 chỉ có vài ngày.")


def level_funnel():
    d = read("T03_level_funnel.csv")
    top = d.users.iloc[0]
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.barh(d.step_name, d.users, color=BLUE, height=0.6)
    for y, v in enumerate(d.users):
        ax.text(v, y, f" {num(v)} ({pct(v / top)})", va="center", fontsize=9)
    ax.invert_yaxis()
    ax.set_xlim(0, top * 1.22)
    ax.xaxis.set_major_formatter(lambda v, _: num(v))
    ax.grid(axis="y", visible=False)
    ax.set_title("Level funnel chế độ Progressive (user mới)")
    save(fig, "T04_level_funnel.png", "Nguồn: data/T03_level_funnel.csv. % tính trên user mở app lần đầu.")


def level_pass_rate():
    d = read("T03_level_difficulty.csv")
    d = d[d.users_start > 0]
    low = d.pass_rate < 0.7
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.bar(d.level[~low], d.pass_rate[~low], color=GRAY, width=0.75, label="Từ 70% trở lên")
    ax.bar(d.level[low], d.pass_rate[low], color=BLUE, width=0.75, label="Dưới 70%")
    for level, rate in zip(d.level[low], d.pass_rate[low]):
        ax.text(level, rate + 0.012, pct(rate), ha="center", fontsize=7.5)
    ax.set_xticks(d.level)
    ax.tick_params(axis="x", labelsize=8)
    ax.set_xlabel("Màn")
    ax.set_ylim(0, 1.1)
    ax.yaxis.set_major_formatter(lambda v, _: pct(v, 0))
    ax.grid(axis="x", visible=False)
    ax.set_title("Tỷ lệ user qua được từng màn (Progressive)")
    ax.legend(loc="upper right", ncols=2)
    save(fig, "T04_level_pass_rate.png",
         "Nguồn: data/T03_level_difficulty.csv. Tỷ lệ = user qua màn / user bắt đầu màn, mọi user.")


def platform_retention():
    d = read("T03_platform_compare.csv").set_index("platform").loc[["ANDROID", "IOS"]]
    fig, axes = plt.subplots(1, 2, figsize=(9, 4))
    for ax, day in [(axes[0], "d1"), (axes[1], "d7")]:
        for offset, col, color, label in [
            (-0.2, f"{day}_retention", ORANGE, "Active bất kỳ"),
            (0.2, f"{day}_retention_in_app", BLUE, "Loại event hệ thống"),
        ]:
            ax.bar([i + offset for i in range(2)], d[col], width=0.38, color=color, label=label)
            for i, v in enumerate(d[col]):
                ax.text(i + offset, v, pct(v), ha="center", va="bottom", fontsize=9)
        ax.set_xticks(range(2), ["Android", "iOS"])
        ax.set_title(f"{day.upper()} retention")
        ax.set_ylim(0, d[f"{day}_retention"].max() * 1.3)
        ax.yaxis.set_major_formatter(lambda v, _: pct(v, 0))
        ax.grid(axis="x", visible=False)
    axes[0].legend(loc="upper right", fontsize=8)
    save(fig, "T04_platform_retention.png", "Nguồn: data/T03_platform_compare.csv")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for chart in (dau, retention_trend, day0_wins, wins_controlled, level_funnel, level_pass_rate, platform_retention):
        chart()
