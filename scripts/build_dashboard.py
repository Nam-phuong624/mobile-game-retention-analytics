"""Sinh dashboard/index.html từ CSV trong data/ (Plotly tải qua CDN).

Chạy: python scripts/build_dashboard.py
Mọi con số trên trang đều đọc từ CSV, không nhập tay.
"""
import html
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "dashboard" / "index.html"

BLUE, ORANGE, GRAY = "#257de0", "#f47230", "#c2c2c2"
INK, INK2, GRID = "#191919", "#666666", "#e7e7e7"
PLATFORMS = [("ANDROID", "Android", BLUE), ("IOS", "iOS", ORANGE)]


def read(name):
    return pd.read_csv(DATA / name, dtype={"app_version": str})


def num(x):
    return f"{int(x):,}".replace(",", ".")


def pct(x, digits=1):
    return "–" if pd.isna(x) else f"{x * 100:.{digits}f}%".replace(".", ",")


class Charts:
    """Chèn thư viện plotly.js đúng một lần, ở biểu đồ đầu tiên."""

    def __init__(self):
        self.loaded = False

    def render(self, fig, title, note, height=340):
        fig.update_layout(
            height=height, margin=dict(l=10, r=20, t=30, b=10), paper_bgcolor="white",
            plot_bgcolor="white", separators=",.",
            font=dict(family='system-ui, -apple-system, "Segoe UI", sans-serif', color=INK, size=13),
            legend=dict(orientation="h", y=1.12, x=0),
        )
        fig.update_xaxes(gridcolor=GRID, linecolor=GRAY, automargin=True, tickfont=dict(color=INK2))
        fig.update_yaxes(gridcolor=GRID, linecolor=GRAY, automargin=True, tickfont=dict(color=INK2))
        include = False if self.loaded else "cdn"
        self.loaded = True
        body = fig.to_html(full_html=False, include_plotlyjs=include,
                           config={"displayModeBar": False, "responsive": True})
        return f'<div class="card"><h3>{title}</h3>{body}<p class="note">{note}</p></div>'


def table(df, headers, formats):
    head = "".join(f"<th>{html.escape(h)}</th>" for h in headers)
    rows = "".join(
        "<tr>" + "".join(f"<td>{html.escape(str(f(v)))}</td>" for f, v in zip(formats, row)) + "</tr>"
        for row in df.itertuples(index=False, name=None)
    )
    return f"<div class='scroll'><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>"


def data_view(df, headers, formats, label="Xem bảng số"):
    return f"<details><summary>{label}</summary>{table(df, headers, formats)}</details>"


def tile(label, value, note):
    return f'<div class="tile"><span>{label}</span><strong>{value}</strong><small>{note}</small></div>'


def overview(charts):
    profile = pd.read_json(DATA / "T00_profile.json", typ="series")
    seg = read("T03_activation_retention.csv")
    all_new = seg[seg.segment_type == "all"].iloc[0]
    weekly = read("T03_weekly_north_star.csv")
    full = weekly[weekly.days_with_data == 7]
    last = full.iloc[-1]
    tiles = "".join([
        tile("Weekly Winning Players", num(last.wwp), f"North Star, tuần bắt đầu {last.week_start}"),
        tile("User mới", num(all_new.users), "có first_open trong 114 ngày"),
        tile("D1 retention", pct(all_new.d1_retention), "user mới, loại event hệ thống"),
        tile("D7 retention", pct(all_new.d7_retention), "user mới, loại event hệ thống"),
        tile("Tổng user", num(profile.user_count), f"{profile.min_date} → {profile.max_date}"),
    ])

    fig = go.Figure()
    fig.add_bar(x=full.week_start, y=full.wau - full.wwp, name="Active, chưa thắng ván nào", marker_color=GRAY)
    fig.add_bar(x=full.week_start, y=full.wwp, name="Winning Players (WWP)", marker_color=BLUE)
    fig.data = fig.data[::-1]
    fig.update_layout(barmode="stack", bargap=0.25, hovermode="x unified")
    north = charts.render(fig, "North Star theo tuần (cột = WAU)",
                          "Chỉ gồm tuần đủ 7 ngày. Nguồn: data/T03_weekly_north_star.csv")

    dau = read("T03_dau.csv")
    fig = go.Figure()
    for key, label, color in PLATFORMS:
        d = dau[dau.platform == key]
        fig.add_scatter(x=d.event_date, y=d.dau, name=label, mode="lines", line=dict(color=color, width=2))
    fig.update_layout(hovermode="x unified")
    fig.update_yaxes(rangemode="tozero")
    daily = charts.render(fig, "DAU theo platform", "Bấm vào chú giải để ẩn/hiện platform. Nguồn: data/T03_dau.csv")

    weekly_view = data_view(weekly, ["Tuần", "Số ngày có dữ liệu", "WAU", "WWP"], [str, str, num, num])
    return f'<div class="tiles">{tiles}</div>{north}{weekly_view}{daily}'


def retention(charts):
    cohort = read("T03_retention_cohort.csv")
    cohort["week"] = pd.to_datetime(cohort.cohort_date).dt.to_period("W-SUN").dt.start_time.dt.strftime("%Y-%m-%d")
    fig = go.Figure()
    for col, label, color in [("d1_retention", "D1", BLUE), ("d7_retention", "D7", ORANGE)]:
        d = cohort.dropna(subset=[col]).assign(returned=lambda x: x[col] * x.cohort_size)
        g = d.groupby("week")[["returned", "cohort_size"]].sum()
        fig.add_scatter(x=g.index, y=g.returned / g.cohort_size, name=label, mode="lines+markers",
                        line=dict(color=color, width=2), marker=dict(size=8),
                        customdata=g.cohort_size, hovertemplate="%{y:.1%} (n = %{customdata})")
    fig.update_layout(hovermode="x unified")
    fig.update_yaxes(tickformat=".0%", rangemode="tozero")
    trend = charts.render(fig, "Retention theo tuần cài",
                          "Active bất kỳ, gồm cả event hệ thống. Nguồn: data/T03_retention_cohort.csv")

    seg = read("T03_activation_retention.csv")
    d = seg[seg.segment_type == "day0_wins"].sort_values("segment")
    labels = [s.split(". ", 1)[1] for s in d.segment]
    fig = make_subplots(rows=1, cols=2, shared_yaxes=True, subplot_titles=("D1", "D7"))
    for i, col in enumerate(["d1_retention", "d7_retention"], 1):
        fig.add_bar(row=1, col=i, x=d[col], y=labels, orientation="h", marker_color=BLUE, showlegend=False,
                    text=[pct(v) for v in d[col]], textposition="outside", cliponaxis=False,
                    customdata=d.users, hovertemplate="%{y}: %{x:.1%}<br>n = %{customdata}<extra></extra>")
        fig.update_xaxes(row=1, col=i, tickformat=".0%", range=[0, d[col].max() * 1.3])
    fig.update_yaxes(autorange="reversed")
    wins = charts.render(fig, "Retention theo số ván thắng ở ngày cài",
                         "Loại event hệ thống. Tương quan, không phải nhân quả. "
                         "Nguồn: data/T03_activation_retention.csv", height=320)
    wins += data_view(d[["segment", "users", "d1_retention", "d7_retention"]],
                      ["Nhóm", "User mới", "D1", "D7"], [str, num, pct, pct])

    plat = read("T03_platform_compare.csv")
    plat_view = table(plat[["platform", "users", "d1_retention", "d1_retention_in_app",
                            "d7_retention", "d7_retention_in_app"]],
                      ["Platform", "User mới", "D1 (active bất kỳ)", "D1 (loại hệ thống)",
                       "D7 (active bất kỳ)", "D7 (loại hệ thống)"], [str, num, pct, pct, pct, pct])
    platform_card = (f'<div class="card"><h3>Android và iOS</h3>{plat_view}'
                     '<p class="note">Nguồn: data/T03_platform_compare.csv</p></div>')
    return trend + wins + platform_card


def funnel(charts):
    f = read("T03_level_funnel.csv")
    fig = go.Figure(go.Bar(
        x=f.users, y=f.step_name, orientation="h", marker_color=BLUE, cliponaxis=False,
        text=[f"{num(u)} ({pct(u / f.users.iloc[0])})" for u in f.users], textposition="outside",
        hovertemplate="%{y}: %{x:,} user<extra></extra>",
    ))
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(range=[0, f.users.max() * 1.25])
    steps = charts.render(fig, "Level funnel Progressive (user mới)", "Nguồn: data/T03_level_funnel.csv")
    steps += data_view(f, ["Bước", "Tên bước", "User"], [str, str, num])

    lv = read("T03_level_difficulty.csv")
    lv = lv[lv.users_start > 0]
    fig = go.Figure()
    for mask, label, color in [(lv.pass_rate < 0.7, "Dưới 70%", BLUE), (lv.pass_rate >= 0.7, "Từ 70% trở lên", GRAY)]:
        d = lv[mask]
        fig.add_bar(x=d.level, y=d.pass_rate, name=label, marker_color=color,
                    customdata=d[["users_start", "users_complete", "fails"]],
                    hovertemplate=("Màn %{x}: %{y:.1%}<br>%{customdata[1]}/%{customdata[0]} user qua"
                                   "<br>%{customdata[2]} lượt thua<extra></extra>"))
    fig.update_xaxes(dtick=1, title_text="Màn")
    fig.update_yaxes(tickformat=".0%", range=[0, 1])
    levels = charts.render(fig, "Tỷ lệ user qua được từng màn", "Mọi user. Nguồn: data/T03_level_difficulty.csv")
    levels += data_view(lv[["level", "users_start", "users_complete", "pass_rate", "fails"]],
                        ["Màn", "User bắt đầu", "User qua", "Tỷ lệ qua", "Lượt thua"],
                        [str, num, num, pct, num])
    return steps + levels


def versions(charts):
    v = read("T03_version_quality.csv")
    v["name"] = v.platform.map({"ANDROID": "Android", "IOS": "iOS"}) + " " + v.app_version
    view = table(v[["name", "users", "d1_retention", "uninstall_rate", "crash_rate",
                    "d7_eligible_users", "first_install_date", "last_install_date"]],
                 ["Version", "User mới", "D1", "Gỡ trong 7 ngày", "Crash trong 7 ngày",
                  "User đủ 7 ngày", "Cài sớm nhất", "Cài muộn nhất"],
                 [str, num, pct, pct, pct, num, str, str])
    card = (f'<div class="card"><h3>Chất lượng theo version</h3>{view}'
            '<p class="note">Gỡ app chỉ đo được trên Android. "–" = chưa đủ dữ liệu. Các version cài ở những '
            'khoảng thời gian khác nhau nên không so trực tiếp được. Nguồn: data/T03_version_quality.csv</p></div>')

    m = read("T04_ios_version_by_month.csv")
    fig = go.Figure()
    for version, color in [("2.6.30", BLUE), ("2.6.31", ORANGE)]:
        d = m[m.app_version == version]
        fig.add_bar(x=d.install_month, y=d.d1_retention, name=f"iOS {version}", marker_color=color,
                    text=[pct(x) for x in d.d1_retention], textposition="outside",
                    customdata=d.users, hovertemplate="%{y:.1%} (n = %{customdata})")
    fig.update_xaxes(type="category")
    fig.update_yaxes(tickformat=".0%", range=[0, m.d1_retention.max() * 1.25])
    fair = charts.render(fig, "D1 của version iOS trong cùng tháng cài",
                         "Nguồn: data/T04_ios_version_by_month.csv")
    return card + fair


CSS = """
:root{color-scheme:light}
*{box-sizing:border-box}
body{margin:0;background:#f9f9f9;color:#191919;font:14px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
header,nav,main,footer{max-width:1040px;margin:0 auto;padding:0 16px}
header{padding-top:24px}h1{margin:0;font-size:22px}h2{margin:32px 0 12px;font-size:18px}
h3{margin:0 0 8px;font-size:15px}
nav{position:sticky;top:0;background:#f9f9f9;padding-top:10px;padding-bottom:10px;z-index:5}
nav a{margin-right:16px;color:#1b64be;text-decoration:none}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin-bottom:12px}
.tile,.card{background:#fff;border:1px solid rgba(11,11,11,.1);border-radius:8px;padding:14px}
.tile span,.tile small{display:block;color:#666}.tile strong{display:block;font-size:28px;font-weight:600}
.card{margin-bottom:12px}.note{margin:6px 0 0;color:#666;font-size:12px}
details{margin:-4px 0 16px}summary{cursor:pointer;color:#1b64be}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;background:#fff;font-variant-numeric:tabular-nums}
th,td{border-bottom:1px solid #e7e7e7;padding:6px 10px;text-align:right;white-space:nowrap}
th:first-child,td:first-child{text-align:left}th{color:#666;font-weight:600}
footer{padding:24px 16px;color:#666;font-size:12px}
"""


def main():
    charts = Charts()
    sections = [("overview", "Tổng quan", overview), ("retention", "Retention", retention),
                ("funnel", "Funnel và độ khó", funnel), ("versions", "Version", versions)]
    nav = "".join(f'<a href="#{i}">{t}</a>' for i, t, _ in sections)
    body = "".join(f'<section id="{i}"><h2>{t}</h2>{build(charts)}</section>' for i, t, build in sections)
    page = (
        '<!DOCTYPE html>\n<html lang="vi"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>Flood-It! Product Dashboard</title><style>{CSS}</style></head><body>"
        "<header><h1>Flood-It! — Product Dashboard</h1>"
        "<p>Dữ liệu Firebase công khai, đã làm mờ (2018). Ảnh chụp tĩnh, không tự cập nhật.</p></header>"
        f"<nav>{nav}</nav><main>{body}</main>"
        "<footer>Sinh bởi scripts/build_dashboard.py từ các file trong data/.</footer></body></html>\n"
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(page, encoding="utf-8")
    print(f"  {OUT.relative_to(ROOT)} ({len(page.encode('utf-8')) / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
