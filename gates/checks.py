"""Kiểm định nội dung cho từng task. FILE ĐƯỢC BẢO VỆ - KHÔNG SỬA.

Chỉ dùng thư viện chuẩn để gate chạy được ở mọi môi trường.
Mỗi hàm check_Txx(root) trả về danh sách lỗi (rỗng = đạt).
"""
import csv
import json
import math
import re
from pathlib import Path
from statistics import NormalDist


# ---------- tiện ích ----------
def _read_csv(root, rel, errors):
    p = root / rel
    if not p.is_file():
        errors.append(f"Thiếu file {rel}")
        return None
    try:
        with p.open(encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))
    except Exception as e:  # noqa: BLE001
        errors.append(f"Không đọc được {rel}: {e}")
        return None


def _cols(rows, rel, cols, errors):
    if rows is None:
        return False
    if not rows:
        errors.append(f"{rel} không có dòng dữ liệu")
        return False
    missing = [c for c in cols if c not in rows[0]]
    if missing:
        errors.append(f"{rel} thiếu cột: {', '.join(missing)}")
        return False
    return True


def _num(v):
    try:
        return float(str(v).strip())
    except ValueError:
        return None


def _rate_ok(v, allow_blank=True):
    s = str(v).strip() if v is not None else ""
    if s == "" or s.lower() in ("nan", "none", "null"):
        return allow_blank
    x = _num(s)
    return x is not None and 0.0 <= x <= 1.0


def _text(root, rel, errors):
    p = root / rel
    if not p.is_file():
        errors.append(f"Thiếu file {rel}")
        return None
    return p.read_text(encoding="utf-8", errors="replace")


def _headings(text):
    return [ln.lstrip("#").strip().lower() for ln in text.splitlines() if ln.lstrip().startswith("#")]


def _need_headings(text, rel, needed, errors):
    hs = _headings(text)
    for n in needed:
        if not any(n.lower() in h for h in hs):
            errors.append(f"{rel} thiếu tiêu đề chứa '{n}'")


def _need_files(root, rels, errors):
    for r in rels:
        if not (root / r).is_file():
            errors.append(f"Thiếu file {r}")


# ---------- T00 ----------
def check_T00(root):
    e = []
    _need_files(root, ["sql/T00_profile.sql"], e)
    p = root / "data/T00_profile.json"
    if not p.is_file():
        return e + ["Thiếu file data/T00_profile.json"]
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except Exception as ex:  # noqa: BLE001
        return e + [f"data/T00_profile.json không phải JSON hợp lệ: {ex}"]
    for k in ("event_count", "user_count", "day_count", "min_date", "max_date", "platforms"):
        if k not in d:
            e.append(f"T00_profile.json thiếu khóa {k}")
    for k in ("event_count", "user_count", "day_count"):
        if k in d and not (_num(d[k]) or 0) > 0:
            e.append(f"T00_profile.json: {k} phải > 0")
    if "platforms" in d and not (isinstance(d["platforms"], list) and d["platforms"]):
        e.append("T00_profile.json: platforms phải là list không rỗng")
    return e


# ---------- T01 ----------
def check_T01(root):
    e = []
    _need_files(root, ["sql/T01_event_counts.sql", "sql/T01_event_params.sql"], e)
    rel = "data/T01_event_counts.csv"
    rows = _read_csv(root, rel, e)
    top = []
    if _cols(rows, rel, ["event_name", "event_count", "user_count"], e):
        if len(rows) < 5:
            e.append(f"{rel} cần ≥ 5 dòng")
        bad = [r["event_name"] for r in rows if _num(r["event_count"]) is None or _num(r["user_count"]) is None]
        if bad:
            e.append(f"{rel}: event_count/user_count không phải số ở {bad[:3]}")
        else:
            top = [r["event_name"] for r in sorted(rows, key=lambda r: -_num(r["event_count"]))[:10]]
    rel2 = "data/T01_event_params.csv"
    _cols(_read_csv(root, rel2, e), rel2, ["event_name", "param_key", "n"], e)
    md = _text(root, "docs/01_event_dictionary.md", e)
    if md is not None:
        miss = [t for t in top if t and t not in md]
        if miss:
            e.append(f"docs/01_event_dictionary.md chưa nhắc các event top 10: {miss}")
        _need_headings(md, "docs/01_event_dictionary.md", ["Sự kiện liên quan kiếm tiền"], e)
    return e


# ---------- T02 ----------
def check_T02(root):
    e = []
    rel = "docs/02_metrics.md"
    md = _text(root, rel, e)
    if md is None:
        return e
    _need_headings(md, rel, ["North Star", "Chỉ số đầu vào", "Chỉ số bảo vệ", "Công thức"], e)
    low = md.lower()
    for kw in ("dau", "d1", "d7", "funnel", "version"):
        if kw not in low:
            e.append(f"{rel} chưa định nghĩa chỉ số liên quan '{kw}'")
    return e


# ---------- T03 ----------
T03_SPEC = {
    "data/T03_dau.csv": ["event_date", "platform", "dau"],
    "data/T03_retention_cohort.csv": ["cohort_date", "cohort_size", "d1_retention", "d7_retention"],
    "data/T03_level_funnel.csv": ["step_order", "step_name", "users"],
    "data/T03_platform_compare.csv": ["platform", "users", "d1_retention", "d7_retention"],
    "data/T03_version_quality.csv": ["app_version", "platform", "users", "d1_retention", "uninstall_rate"],
}


def check_T03(root):
    e = []
    data = {}
    for rel, cols in T03_SPEC.items():
        sql = "sql/" + Path(rel).stem + ".sql"
        _need_files(root, [sql], e)
        rows = _read_csv(root, rel, e)
        if _cols(rows, rel, cols, e):
            data[rel] = rows
    r = data.get("data/T03_dau.csv")
    if r is not None:
        if len(r) < 30:
            e.append("T03_dau.csv cần ≥ 30 dòng")
        if any(not (_num(x["dau"]) or 0) > 0 for x in r):
            e.append("T03_dau.csv: dau phải > 0")
    r = data.get("data/T03_retention_cohort.csv")
    if r is not None:
        if len(r) < 7:
            e.append("T03_retention_cohort.csv cần ≥ 7 dòng")
        if any(not (_num(x["cohort_size"]) or 0) > 0 for x in r):
            e.append("T03_retention_cohort.csv: cohort_size phải > 0")
        if any(not (_rate_ok(x["d1_retention"]) and _rate_ok(x["d7_retention"])) for x in r):
            e.append("T03_retention_cohort.csv: retention phải trong [0,1]")
        if all(str(x["d1_retention"]).strip() == "" for x in r):
            e.append("T03_retention_cohort.csv: d1_retention trống toàn bộ")
    r = data.get("data/T03_level_funnel.csv")
    if r is not None:
        if len(r) < 3:
            e.append("T03_level_funnel.csv cần ≥ 3 bước")
        orders = [_num(x["step_order"]) for x in r]
        if None in orders or orders != sorted(orders) or len(set(orders)) != len(orders):
            e.append("T03_level_funnel.csv: step_order phải là số tăng dần, không trùng")
        if any((_num(x["users"]) is None or _num(x["users"]) < 0) for x in r):
            e.append("T03_level_funnel.csv: users phải ≥ 0")
    r = data.get("data/T03_platform_compare.csv")
    if r is not None and any(not (_rate_ok(x["d1_retention"]) and _rate_ok(x["d7_retention"])) for x in r):
        e.append("T03_platform_compare.csv: retention phải trong [0,1]")
    r = data.get("data/T03_version_quality.csv")
    if r is not None:
        if len(r) < 2:
            e.append("T03_version_quality.csv cần ≥ 2 dòng")
        if any(not (_rate_ok(x["d1_retention"]) and _rate_ok(x["uninstall_rate"])) for x in r):
            e.append("T03_version_quality.csv: tỷ lệ phải trong [0,1]")
    return e


# ---------- T04 ----------
def check_T04(root):
    e = []
    figs = list((root / "reports/figures").glob("*.png"))
    if len(figs) < 4:
        e.append(f"reports/figures cần ≥ 4 file PNG (đang có {len(figs)})")
    rel = "docs/04_insights.md"
    md = _text(root, rel, e)
    if md is None:
        return e
    blocks = re.split(r"(?m)^###\s+", md)
    insights = [b for b in blocks[1:] if b.lower().startswith("insight")]
    if len(insights) < 3:
        e.append(f"{rel} cần ≥ 3 mục '### Insight' (đang có {len(insights)})")
    for i, b in enumerate(insights, 1):
        ev = [ln for ln in b.splitlines() if "bằng chứng" in ln.lower()]
        if not ev:
            e.append(f"Insight {i}: thiếu dòng 'Bằng chứng'")
        else:
            joined = " ".join(ev)
            datas = re.findall(r"data/T03_[\w\-]+\.csv", joined)
            figs_ref = re.findall(r"reports/figures/[\w\-\.]+\.png", joined)
            if not any((root / d).is_file() for d in datas):
                e.append(f"Insight {i}: 'Bằng chứng' phải trỏ tới file data/T03_...csv tồn tại")
            if not any((root / f).is_file() for f in figs_ref):
                e.append(f"Insight {i}: 'Bằng chứng' phải trỏ tới file reports/figures/...png tồn tại")
        if "đề xuất" not in b.lower():
            e.append(f"Insight {i}: thiếu dòng 'Đề xuất'")
    _need_headings(md, rel, ["Giới hạn dữ liệu"], e)
    return e


# ---------- T05 ----------
def check_T05(root):
    e = []
    html = _text(root, "dashboard/index.html", e)
    if html is not None:
        if len(html.encode("utf-8")) < 5000:
            e.append("dashboard/index.html quá nhỏ (< 5 KB), có vẻ chưa có biểu đồ")
        for sec in ("overview", "retention", "funnel", "versions"):
            if not re.search(rf'id\s*=\s*["\']{sec}["\']', html):
                e.append(f'dashboard/index.html thiếu phần id="{sec}"')
    md = _text(root, "docs/05_looker_studio_guide.md", e)
    if md is not None:
        steps = re.findall(r"(?m)^\s*\d+\.\s+\S", md)
        if len(steps) < 5:
            e.append("docs/05_looker_studio_guide.md cần ≥ 5 bước đánh số")
    return e


# ---------- T06 ----------
def expected_n(baseline, mde, alpha, power):
    p1, p2 = baseline, baseline + mde
    pbar = (p1 + p2) / 2
    za = NormalDist().inv_cdf(1 - alpha / 2)
    zb = NormalDist().inv_cdf(power)
    n = (za * math.sqrt(2 * pbar * (1 - pbar)) + zb * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2 / mde ** 2
    return math.ceil(n)


def _num_variants(n):
    n = int(n)
    plain = str(n)
    return {plain, f"{n:,}", f"{n:,}".replace(",", "."), f"{n:,}".replace(",", " ")}


def check_T06(root):
    e = []
    prd = _text(root, "docs/06_prd.md", e)
    if prd is not None:
        _need_headings(prd, "docs/06_prd.md",
                       ["Vấn đề", "Bằng chứng", "Giải pháp", "Chỉ số thành công", "Ngoài phạm vi", "Rủi ro"], e)
    ab = _text(root, "docs/06_ab_test_plan.md", e)
    if ab is not None:
        _need_headings(ab, "docs/06_ab_test_plan.md",
                       ["Giả thuyết", "Chỉ số chính", "Chỉ số bảo vệ", "Phân nhóm", "Cỡ mẫu", "Thời gian",
                        "Tiêu chí quyết định"], e)
    _need_files(root, ["scripts/sample_size.py"], e)
    p = root / "data/T06_sample_size.json"
    if not p.is_file():
        return e + ["Thiếu file data/T06_sample_size.json"]
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except Exception as ex:  # noqa: BLE001
        return e + [f"T06_sample_size.json không hợp lệ: {ex}"]
    keys = ["baseline", "mde_abs", "alpha", "power", "n_per_variant", "daily_eligible_users", "days_needed",
            "baseline_source"]
    miss = [k for k in keys if k not in d]
    if miss:
        return e + [f"T06_sample_size.json thiếu khóa {miss}"]
    try:
        b, m, a, pw = (float(d[k]) for k in ("baseline", "mde_abs", "alpha", "power"))
        n, daily, days = int(d["n_per_variant"]), float(d["daily_eligible_users"]), int(d["days_needed"])
    except (TypeError, ValueError) as ex:
        return e + [f"T06_sample_size.json có giá trị không phải số: {ex}"]
    if not (0 < b < 1 and m > 0 and b + m < 1 and 0 < a < 0.5 and 0.5 < pw < 1 and daily > 0):
        return e + ["T06_sample_size.json: tham số ngoài miền hợp lệ"]
    exp = expected_n(b, m, a, pw)
    if abs(n - exp) / exp > 0.03:
        e.append(f"n_per_variant={n} lệch so với công thức ({exp})")
    exp_days = math.ceil(2 * n / daily)
    if abs(days - exp_days) > 1:
        e.append(f"days_needed={days} lệch so với công thức ({exp_days})")
    src = str(d["baseline_source"])
    if not (src.startswith("data/T03_") and (root / src).is_file()):
        e.append("baseline_source phải là file data/T03_...csv tồn tại")
    if ab is not None and not any(v in ab for v in _num_variants(n)):
        e.append("docs/06_ab_test_plan.md chưa ghi đúng con số n_per_variant")
    return e


# ---------- T07 ----------
def check_T07(root):
    e = []
    wf = list((root / "wireframes").glob("*.html"))
    if len(wf) < 2:
        e.append(f"wireframes/ cần ≥ 2 file .html (đang có {len(wf)})")
    rel = "backlog/user_stories.csv"
    rows = _read_csv(root, rel, e)
    cols = ["id", "sprint", "title", "user_story", "acceptance_criteria", "story_points", "priority"]
    if not _cols(rows, rel, cols, e):
        return e
    if len(rows) < 6:
        e.append(f"{rel} cần ≥ 6 user story")
    ids = [r["id"].strip() for r in rows]
    if len(set(ids)) != len(ids) or "" in ids:
        e.append(f"{rel}: id trống hoặc trùng")
    sprints = {r["sprint"].strip() for r in rows}
    if not sprints <= {"Sprint 1", "Sprint 2"} or sprints != {"Sprint 1", "Sprint 2"}:
        e.append(f"{rel}: sprint chỉ được là 'Sprint 1'/'Sprint 2' và phải dùng cả hai")
    for r in rows:
        rid = r["id"]
        if r["story_points"].strip() not in {"1", "2", "3", "5", "8", "13"}:
            e.append(f"{rel} {rid}: story_points không hợp lệ")
        if r["priority"].strip() not in {"Must", "Should", "Could", "Won't"}:
            e.append(f"{rel} {rid}: priority không hợp lệ")
        if not r["user_story"].strip().startswith("Là "):
            e.append(f"{rel} {rid}: user_story phải bắt đầu bằng 'Là '")
        ac = r["acceptance_criteria"]
        if "Khi" not in ac and "Given" not in ac:
            e.append(f"{rel} {rid}: acceptance_criteria phải chứa 'Khi' hoặc 'Given'")
    return e


# ---------- T08 ----------
def check_T08(root):
    e = []
    rel = "README.md"
    md = _text(root, rel, e)
    if md is not None:
        _need_headings(md, rel, ["Tóm tắt", "Kỹ năng thể hiện", "Cấu trúc", "Cách chạy lại", "Kết quả chính",
                                 "Giới hạn"], e)
        low = md.lower()
        if "làm mờ" not in low:
            e.append("README.md phải nêu giới hạn dữ liệu đã 'làm mờ'")
        if "kế hoạch" not in low:
            e.append("README.md phải nêu A/B test mới ở mức 'kế hoạch'")
    cv = _text(root, "docs/08_cv_bullets.md", e)
    if cv is not None:
        bullets = [ln for ln in cv.splitlines() if ln.strip().startswith("- ")]
        if not 2 <= len(bullets) <= 4:
            e.append(f"docs/08_cv_bullets.md cần 2–4 gạch đầu dòng (đang có {len(bullets)})")
    return e


CHECKS = {f"T0{i}": globals()[f"check_T0{i}"] for i in range(9)}
