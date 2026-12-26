"""Lịch học hằng tuần và luồng gửi email nhắc.

Một buổi chỉ lưu `bat_dau` (giây epoch của buổi kế tiếp) và `truoc` (nhắc sớm bao nhiêu phút). Việt Nam không đổi giờ
theo mùa nên cộng đúng 7 ngày là ra buổi tuần sau, và thứ, giờ luôn suy ngược được từ `bat_dau`.
"""
import logging
import re
import threading
import time
from datetime import datetime, timedelta, timezone

import tai_khoan
from mon import CHUONG_TAT
from thuat_toan import DANH_MUC

TUAN = 7 * 86400
MAX_BUOI = 14                                        # số buổi mỗi tuần của một tài khoản; Brevo miễn phí chỉ gửi 300 email/ngày
TRE = 1800                                           # web ngủ hoặc lỗi mạng quá giờ học 30 phút thì bỏ, không nhắc muộn nữa
VN = timezone(timedelta(hours=7))
THU = ('Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy', 'Chủ Nhật')
NHAC_TRUOC = {10: '10 phút trước', 30: '30 phút trước', 60: '1 giờ trước', 1440: '1 ngày trước'}
_doi = threading.Event()


def thu_gio(buoi):
    """(0..6, 'HH:MM') theo giờ Việt Nam."""
    luc = datetime.fromtimestamp(buoi['bat_dau'], VN)
    return luc.weekday(), luc.strftime('%H:%M')


def buoi_toi(thu, gio, bay_gio):
    """Epoch của lần kế tiếp rơi vào thứ (0 = Thứ Hai) và giờ 'HH:MM' này."""
    nay = datetime.fromtimestamp(bay_gio, VN)
    luc = (nay - timedelta(days=nay.weekday() - thu)).replace(hour=int(gio[:2]), minute=int(gio[3:]), second=0, microsecond=0)
    return int(luc.timestamp()) + (TUAN if luc <= nay else 0)


def cua(uid):
    return sorted(tai_khoan.tat_ca('SELECT * FROM lich_hoc WHERE nguoi_dung = ?', uid), key=thu_gio)


def them(uid, cac_thu, gio, truoc, chuong, lang):
    """Thêm mỗi thứ một buổi, trùng thứ và giờ thì thay buổi cũ. Trả về thông báo lỗi hoặc None."""
    if not cac_thu or not cac_thu <= set(range(7)):
        return 'Hãy chọn ít nhất một ngày trong tuần.'
    if not re.fullmatch(r'([01][0-9]|2[0-3]):[0-5][0-9]', gio):
        return 'Giờ học không hợp lệ.'
    if truoc not in NHAC_TRUOC or chuong and chuong not in dict(CHUONG_TAT):
        return 'Dữ liệu không hợp lệ.'
    co, moi = cua(uid), {(thu, gio) for thu in cac_thu}
    if len({thu_gio(b) for b in co} | moi) > MAX_BUOI:
        return 'Mỗi tài khoản đặt được tối đa 14 buổi mỗi tuần.'
    for b in co:
        if thu_gio(b) in moi:
            xoa(uid, b['id'])
    for thu in sorted(cac_thu):
        tai_khoan._chay('INSERT INTO lich_hoc (nguoi_dung, bat_dau, truoc, chuong, lang) VALUES (?, ?, ?, ?, ?)',
                        uid, buoi_toi(thu, gio, time.time()), truoc, chuong, lang)
    _doi.set()


def xoa(uid, ma):
    tai_khoan._chay('DELETE FROM lich_hoc WHERE id = ? AND nguoi_dung = ?', ma, uid)


# ---------- Chủ email đã bấm đồng ý nhận nhắc hay chưa ----------
def dang_bat(uid):
    return tai_khoan._chay('SELECT 1 FROM nhac_lich WHERE nguoi_dung = ?', uid) is not None


def dat_nhac(uid, bat):
    if bat:
        tai_khoan._chay('INSERT INTO nhac_lich (nguoi_dung) VALUES (?) ON CONFLICT (nguoi_dung) DO NOTHING', uid)
        _doi.set()
    else:
        tai_khoan._chay('DELETE FROM nhac_lich WHERE nguoi_dung = ?', uid)


# ---------- Gửi nhắc ----------
def bai_ke_tiep(tien_trinh, chuong):
    """Bài đầu tiên chưa học của chương (chuong rỗng: của cả danh mục); học hết rồi thì quay lại bài đầu."""
    khoa = list(dict(CHUONG_TAT).get(chuong) or DANH_MUC)
    return next((k for k in khoa if not tien_trinh.get(k, {}).get('xong')), khoa[0])


def nhac(gui, bay_gio):
    """Gửi mọi email đã tới giờ, trả về số giây tới lần nhắc kế tiếp (None nếu không còn buổi nào)."""
    loi = False
    for b in tai_khoan.tat_ca('SELECT l.*, n.email, n.tien_trinh FROM lich_hoc l JOIN nguoi_dung n ON n.id = l.nguoi_dung '
                              'JOIN nhac_lich c ON c.nguoi_dung = n.id WHERE l.bat_dau - l.truoc * 60 <= ?', int(bay_gio)):
        sau = b['bat_dau'] + TUAN * (max(0, int(bay_gio) - b['bat_dau']) // TUAN + 1)
        doi = 'UPDATE lich_hoc SET bat_dau = ? WHERE id = ? AND bat_dau = ? RETURNING id'
        # Dời sang tuần sau trước khi gửi: lúc triển khai có hai máy chủ cùng chạy, chỉ máy dời được mới gửi
        if not tai_khoan._chay(doi, sau, b['id'], b['bat_dau']) or bay_gio > b['bat_dau'] + TRE:
            continue
        try:
            gui(b)
        except Exception:
            logging.exception('Không gửi được email nhắc lịch học')
            tai_khoan._chay(doi, b['bat_dau'], b['id'], sau)
            loi = True
    if loi:
        return 60
    toi = tai_khoan._chay('SELECT MIN(l.bat_dau - l.truoc * 60) AS luc FROM lich_hoc l JOIN nhac_lich c ON c.nguoi_dung = l.nguoi_dung')['luc']
    return None if toi is None else max(1, toi - bay_gio)


def chay_nen(gui):
    def vong_lap():
        while True:
            _doi.clear()
            try:
                cho = nhac(gui, time.time())
            except Exception:
                logging.exception('Lỗi luồng nhắc lịch học')
                cho = 60
            # Ngủ tới đúng giờ thay vì hỏi mỗi phút để Neon được ngủ; mỗi giờ xem lại phòng khi máy chủ khác vừa sửa lịch
            _doi.wait(min(cho or 3600, 3600))
    threading.Thread(target=vong_lap, daemon=True, name='nhac-lich').start()
