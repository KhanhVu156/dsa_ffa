"""Mạch mô phỏng gắn vào từng bài lập trình nhúng: mach.txt gồm các mạch mẫu ("@ tên" rồi chữ mạch) và mã Arduino C++, Rust, hoặc dòng "firmware tên" của từng bài ("# khoá | mạch mẫu | giây | nhìn gì ||| tiếng Anh")."""
from pathlib import Path


def doc():
    mau, bai, o = {}, {}, None
    for dong in Path(__file__).with_name("mach.txt").read_text(encoding="utf-8").splitlines():
        if dong.startswith("@ "):
            o = mau[dong[2:].strip()] = []
        elif dong.startswith("# "):
            khoa, ten, giay, nhin = (c.strip() for c in dong[2:].split("|", 3))
            assert khoa not in bai, khoa
            vi, en = (c.strip() for c in nhin.split("|||"))
            o = []
            bai[khoa] = {"mach": "\n".join(mau[ten]).strip(), "giay": float(giay), "nhin": (vi, en), "dong": o}
        elif o is not None:
            o.append(dong)
    for b in bai.values():
        b["ma"] = "\n".join(b.pop("dong")).strip() + "\n"
        if b["ma"].startswith("firmware "):                 # chạy tệp dựng sẵn ở static/firmware/
            b["ma"] = b["ma"].split()[1]
            b["nn"] = "fw"
        else:
            b["nn"] = "rs" if "use bo::" in b["ma"] else "ino"
        b["bo"] = b["mach"].split("bo=")[1].split()[0]
    return bai
