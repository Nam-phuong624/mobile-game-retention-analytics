"""Sinh wireframe low-fi (HTML tĩnh) cho giải pháp ở docs/06_prd.md.

Chạy: python scripts/build_wireframes.py
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "wireframes"

# Bàn mẫu 6x6: chữ cái đại diện màu (wireframe cố ý không dùng màu thật).
BOARD = ["AABCDB", "AACDBC", "ABBDCA", "CBDACB", "DCABDA", "BADCBD"]
SHADE = {"A": "#8a8a8a", "B": "#b0b0b0", "C": "#cfcfcf", "D": "#e9e9e9"}

CSS = """
body{margin:0;padding:24px;background:#f4f4f4;color:#222;font:14px/1.5 system-ui,"Segoe UI",sans-serif}
h1{font-size:18px;margin:0 0 16px}.wrap{display:flex;gap:32px;flex-wrap:wrap;align-items:flex-start}
.phone{width:300px;height:600px;border:3px solid #333;border-radius:36px;background:#fff;padding:20px 16px;
box-sizing:border-box;position:relative;overflow:hidden;display:flex;flex-direction:column;gap:12px}
.bar{display:flex;justify-content:space-between;font-weight:600}
.board{display:grid;grid-template-columns:repeat(6,1fr);gap:2px}
.board div{aspect-ratio:1;display:flex;align-items:center;justify-content:center;font-weight:600}
.colors{display:flex;justify-content:space-around;margin-top:auto}
.colors div{width:52px;height:52px;border-radius:50%;border:2px solid #555;display:flex;align-items:center;
justify-content:center;font-weight:700;box-sizing:border-box}
.colors .hint{border:6px solid #111}
.box{border:2px dashed #555;border-radius:8px;padding:8px 10px;text-align:center}
.btn{border:2px solid #222;border-radius:8px;padding:10px;text-align:center;font-weight:600}
.btn.primary{background:#222;color:#fff}
.veil{position:absolute;inset:0;background:rgba(0,0,0,.45);display:flex;align-items:center;padding:24px}
.modal{background:#fff;border-radius:12px;padding:18px;width:100%;display:flex;flex-direction:column;gap:10px;
text-align:center}
.tag{display:inline-block;width:20px;height:20px;line-height:20px;border-radius:50%;background:#111;color:#fff;
font-size:12px;text-align:center;font-weight:700;border:1px solid #fff}
.notes{max-width:420px}.notes li{margin-bottom:10px}
"""


def tag(n):
    return f'<span class="tag">{n}</span>'


def board(rows):
    cells = "".join(f'<div style="background:{SHADE[c]}">{c}</div>' for row in rows for c in row)
    return f'<div class="board">{cells}</div>'


def colors(hint=None):
    out = "".join(
        f'<div class="{"hint" if c == hint else ""}" style="background:{SHADE[c]}">{c}</div>' for c in "ABCD")
    return f'<div class="colors">{out}</div>'


def page(filename, title, screen, notes):
    items = "".join(f"<li>{n}</li>" for n in notes)
    html = (
        f'<!DOCTYPE html>\n<html lang="vi"><head><meta charset="utf-8"><title>{title}</title>'
        f"<style>{CSS}</style></head><body><h1>{title}</h1>"
        f'<div class="wrap"><div class="phone">{screen}</div><div class="notes">'
        f"<p><strong>Chú thích</strong> (wireframe low-fi, chữ cái thay cho màu)</p><ol>{items}</ol></div></div>"
        "</body></html>\n"
    )
    (OUT / filename).write_text(html, encoding="utf-8")
    print(f"  wireframes/{filename}")


def main():
    OUT.mkdir(exist_ok=True)
    page(
        "01_first_game_hint.html", "Màn hình 1 — Ván đầu dễ, gợi ý từ nước đầu (S1, S2)",
        f'<div class="bar"><span>Ván 1/3</span><span>Còn 14 bước {tag(1)}</span></div>'
        f'<div>{board(BOARD)}</div>'
        f'<div class="box">{tag(2)} Phủ cả bàn bằng một màu, bắt đầu từ góc trên trái</div>'
        f'<div class="box">{tag(3)} Gợi ý: thử màu <strong>B</strong></div>{colors("B")}',
        [
            "Ván đầu dùng bàn S, số bước rộng hơn mức thường (S1). Bộ đếm luôn thấy được.",
            "Một câu hướng dẫn luật chơi, không dùng màn tutorial riêng để không trì hoãn ván đầu.",
            "Ngay từ nước đầu, nút màu nên chọn được viền đậm (S2); ván 2-3 chỉ hiện khi người chơi dừng lâu. "
            "Ghi <code>ftue_hint_shown</code>, <code>ftue_hint_used</code>, và <code>ftue_game_exit</code> "
            "nếu rời ván chưa xong.",
        ],
    )
    page(
        "02_rescue_popup.html", "Màn hình 2 — Cứu thua (S3, phần phụ)",
        f'<div class="bar"><span>Ván 1/3</span><span>Còn 0 bước</span></div><div>{board(BOARD)}</div>{colors()}'
        '<div class="veil"><div class="modal">'
        f"<strong>Sắp được rồi!</strong><span>Tặng bạn 3 bước miễn phí {tag(1)}</span>"
        f'<div class="btn primary">Nhận 3 bước và chơi tiếp {tag(2)}</div>'
        f'<div class="btn">Chơi lại từ đầu {tag(3)}</div></div></div>',
        [
            "Chỉ hiện trong 3 ván đầu, một lần mỗi ván. Không bắt xem quảng cáo.",
            "Nhóm thử nghiệm ghi <code>ftue_rescue_shown</code>; nhóm đối chứng thấy màn thua như cũ. "
            "Phần này là phụ: đa số người chưa thắng không đi tới màn thua.",
            "Luôn có đường từ chối, không chặn người muốn tự thử lại.",
        ],
    )
    page(
        "03_first_win.html", "Màn hình 3 — Thắng ván đầu và bước tiếp theo",
        f'<div class="bar"><span>Ván 1/3</span><span>Thắng!</span></div>'
        f'<div>{board(["AAAAAA"] * 6)}</div>'
        f'<div class="box"><strong>Bạn đã phủ kín bàn</strong><br>Thừa 2 bước {tag(1)}</div>'
        f'<div class="box">Chặng làm quen: 1/3 ván {tag(2)}</div>'
        f'<div style="margin-top:auto" class="btn primary">Chơi ván tiếp {tag(3)}</div>'
        f'<div class="btn">Thử chế độ theo màn {tag(4)}</div>',
        [
            "Ăn mừng chiến thắng và cho thấy còn dư bao nhiêu bước để tạo mục tiêu cải thiện.",
            "Mục tiêu ngắn: thắng 3 ván. Dữ liệu cho thấy nhóm thắng nhiều hơn quay lại nhiều hơn (tương quan).",
            "Nút chính đưa thẳng vào ván tiếp theo, không qua menu.",
            "Lối sang Progressive: user chơi cả hai chế độ ở ngày cài có D1 cao hơn (tương quan).",
        ],
    )


if __name__ == "__main__":
    main()
