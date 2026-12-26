"""Phần cộng đồng: tên hiển thị, bảng xếp hạng CTF, hỏi đáp. Chỉ người đã xác minh email và đặt tên hiển thị mới góp mặt."""
import re
import time

import tai_khoan
from tai_khoan import _chay, tat_ca
from thuat_toan import DANH_MUC
from thuat_toan.bai_tap import BAI_TAP
from thuat_toan.ctf import CTF

DIEM = {1: 10, 2: 20, 3: 30}                         # điểm theo mức khó
MAX_BAI_VIET = 5000                                  # tổng số bài viết giữ trong cơ sở dữ liệu miễn phí
MAX_MOI_NGAY = 20
MOI_TRANG = 30


def dat_ten(uid, ten):
    """Đổi tên hiển thị; rỗng là ẩn khỏi bảng xếp hạng. Trả về thông báo lỗi hoặc None."""
    ten = ' '.join(ten.split())
    if ten and not re.fullmatch(r"[\w .-]{2,30}", ten):
        return 'Tên hiển thị dài 2 đến 30 ký tự, chỉ gồm chữ, số, dấu cách, dấu chấm và gạch ngang.'
    try:
        _chay('UPDATE nguoi_dung SET ten_hien = ? WHERE id = ?', ten, uid)
    except tai_khoan.TRUNG:
        return 'Tên hiển thị này đã có người dùng.'


# ---------- Xếp hạng: chỉ tính cờ do máy chủ tự kiểm tra; bài tập chấm trên máy người học nên không tính được ----------
def ghi_co(uid, khoa):
    _chay('INSERT INTO thanh_tich (nguoi_dung, khoa, diem, luc) VALUES (?, ?, ?, ?) ON CONFLICT (nguoi_dung, khoa) DO NOTHING',
          uid, khoa, DIEM[CTF[khoa]['muc']], int(time.time()))


def xep_hang():
    """50 người cao điểm nhất; bằng điểm thì ai đạt trước đứng trước."""
    return tat_ca("SELECT n.id, n.ten_hien, SUM(t.diem) AS diem, COUNT(*) AS so, MAX(t.luc) AS luc FROM thanh_tich t JOIN nguoi_dung n ON n.id = t.nguoi_dung "
                  "WHERE n.ten_hien <> '' GROUP BY n.id, n.ten_hien ORDER BY diem DESC, luc, n.id LIMIT 50")


# ---------- Hỏi đáp: cha = 0 là câu hỏi, khác 0 là trả lời cho câu hỏi đó ----------
_CHON = 'SELECT b.*, n.ten_hien, (SELECT COUNT(*) FROM bai_viet c WHERE c.cha = b.id) AS so_tra_loi FROM bai_viet b JOIN nguoi_dung n ON n.id = b.nguoi_dung WHERE '


def cau_hoi(bai='', truoc=0):
    return tat_ca(_CHON + "b.cha = 0 AND (? = '' OR b.bai = ?) AND (? = 0 OR b.id < ?) ORDER BY b.id DESC LIMIT ?", bai, bai, truoc, truoc, MOI_TRANG)


def chu_de(ma):
    """[câu hỏi, các trả lời theo thời gian], hoặc [] nếu không có."""
    hoi = tat_ca(_CHON + 'b.cha = 0 AND b.id = ?', ma)
    return hoi and hoi + tat_ca(_CHON + 'b.cha = ? ORDER BY b.id LIMIT 200', ma)


def viet(nd, noi_dung, bai='', cha=0):
    """Đăng câu hỏi hoặc trả lời. Trả về (mã câu hỏi, None) hoặc (None, thông báo lỗi)."""
    noi_dung = noi_dung.replace('\r\n', '\n').strip()
    if not nd['ten_hien'] or not nd['da_xac_minh']:
        return None, 'Hãy xác minh email và đặt tên hiển thị trước khi đăng.'
    if not 10 <= len(noi_dung) <= 3000 or '\0' in noi_dung:
        return None, 'Nội dung dài từ 10 đến 3000 ký tự.'
    if bai and bai not in DANH_MUC and bai not in BAI_TAP and bai not in CTF or cha and not chu_de(cha):
        return None, 'Dữ liệu không hợp lệ.'
    if _chay('SELECT COUNT(*) AS so FROM bai_viet')['so'] >= MAX_BAI_VIET:
        return None, 'Phần hỏi đáp đã đầy. Hãy báo cho người quản trị.'
    if not tai_khoan.con_luot_dat_lai(f"viet:{nd['id']}", MAX_MOI_NGAY):
        return None, 'Bạn đã đăng 20 bài hôm nay. Hãy quay lại vào ngày mai.'
    ma = _chay('INSERT INTO bai_viet (cha, nguoi_dung, bai, noi_dung, luc) VALUES (?, ?, ?, ?, ?) RETURNING id', cha, nd['id'], bai, noi_dung, int(time.time()))['id']
    return cha or ma, None


def xoa_bai(ma, uid=None):
    """Xoá một bài viết cùng các trả lời của nó; uid: chỉ xoá nếu là bài của người này. Trả về bài đã xoá hoặc None."""
    bai = _chay('DELETE FROM bai_viet WHERE id = ? AND (? = 0 OR nguoi_dung = ?) RETURNING *', ma, uid or 0, uid or 0)
    if bai:
        _chay('DELETE FROM bai_viet WHERE cha = ?', ma)
    return bai
