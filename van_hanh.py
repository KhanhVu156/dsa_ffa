"""Vận hành: ghi lại lỗi máy chủ, sao lưu và khôi phục cơ sở dữ liệu.

Khôi phục vào một cơ sở dữ liệu trống:  DATABASE_URL=... python van_hanh.py khoi-phuc sao-luu.jsonl
"""
import hashlib
import io
import json
import logging
import re
import secrets
import sys
import threading
import time
import traceback
import zipfile
from datetime import date, timedelta

import tai_khoan
from tai_khoan import _chay, _dau_hoi, _ket_noi, tat_ca

BANG = ('nguoi_dung', 'lich_hoc', 'nhac_lich', 'thanh_tich', 'bai_viet', 'bao_loi')     # luot_dat_lai và loi_he_thong không cần giữ


# ---------- Giám sát lỗi ----------
JS, GIU = 'js:', {'LIKE': 50, 'NOT LIKE': 200}       # ai cũng gửi được lỗi trình duyệt nên giữ ít hơn, và không đẩy lỗi máy chủ ra ngoài


def _lam_sach(chu):
    return re.sub(r'[^\s@\'"(<]+@[^\s@\'")>]+', '<email>', chu)[-4000:]          # không giữ email của ai trong nhật ký lỗi


def _dau(chu):
    return hashlib.sha256(re.sub(r'\d+|0x[0-9a-f]+', '#', chu).encode()).hexdigest()[:16]


def _luu(dau, chu):
    nay, loai = int(time.time()), 'LIKE' if dau.startswith(JS) else 'NOT LIKE'
    _chay('INSERT INTO loi_he_thong (dau, noi_dung, lan_dau, lan_cuoi, so) VALUES (?, ?, ?, ?, 1) '
          'ON CONFLICT (dau) DO UPDATE SET lan_cuoi = excluded.lan_cuoi, so = loi_he_thong.so + 1', dau, chu, nay, nay)
    _chay(f'DELETE FROM loi_he_thong WHERE dau {loai} ? AND dau NOT IN (SELECT dau FROM loi_he_thong WHERE dau {loai} ? ORDER BY lan_cuoi DESC LIMIT ?)',
          JS + '%', JS + '%', GIU[loai])


def ghi_loi_js(trang, loi, vet, may):
    """Lỗi JavaScript do trình duyệt gửi về: chỉ hiện ở trang quản trị, không gửi email."""
    chu = f'JS {trang} · {loi}\n{vet}\n{may}'.replace('\0', '')
    chu = _lam_sach(re.sub(r'\?[^\s:)]*', '', chu))             # phần sau dấu ? của địa chỉ có thể chứa mã đặt lại mật khẩu
    if tai_khoan.con_luot_dat_lai('loi-js', 300):
        _luu(JS + _dau(f'{trang} {loi}'), chu)


class GhiLoi(logging.Handler):
    """Gom các lỗi giống nhau vào một dòng của bảng loi_he_thong và báo cho người quản trị ở lần đầu trong ngày."""
    def __init__(self, bao):
        super().__init__(logging.ERROR)
        self.bao, self.vua_ghi = bao, {}

    def emit(self, record):
        chu = record.getMessage()
        if record.exc_info and record.exc_info[1]:
            chu += '\n' + ''.join(traceback.format_exception(*record.exc_info))
        chu = _lam_sach(chu)
        dau = _dau(chu)
        if time.time() - self.vua_ghi.get(dau, 0) < 60:                          # lỗi lặp dồn dập chỉ ghi một lần mỗi phút
            return
        if len(self.vua_ghi) > 500:
            self.vua_ghi.clear()
        self.vua_ghi[dau] = time.time()
        threading.Thread(target=self.ghi, args=(dau, chu), daemon=True).start()

    def ghi(self, dau, chu):
        try:
            _luu(dau, chu)
            if tai_khoan.con_luot_dat_lai('loi:' + dau, 1) and tai_khoan.con_luot_dat_lai('loi', 10):
                self.bao(chu.split('\n')[0][:200])
        except Exception as e:                       # cơ sở dữ liệu cũng đang hỏng: chỉ in ra, ghi log ở đây sẽ gọi lại chính hàm này
            print(f'Không lưu được lỗi: {e!r}', file=sys.stderr, flush=True)


# ---------- Sao lưu ----------
def sao_luu(bo_mat_khau=False):
    """Từng dòng JSON: {"bang": tên, "dong": {...}}. bo_mat_khau: tài khoản khôi phục từ bản này phải đặt lại mật khẩu qua email."""
    for bang in BANG:
        for d in tat_ca(f'SELECT * FROM {bang}'):    # shortcut: nạp cả bảng vào RAM, đổi sang đọc từng đoạn khi có hàng chục nghìn tài khoản
            dong = dict(d)
            if bo_mat_khau and 'mat_khau' in dong:
                dong['mat_khau'] = tai_khoan.KHONG_MAT_KHAU + secrets.token_hex(16)
            yield json.dumps({'bang': bang, 'dong': dong}, ensure_ascii=False) + '\n'


def nen(ten, cac_dong):
    o = io.BytesIO()
    with zipfile.ZipFile(o, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr(ten, ''.join(cac_dong))
    return o.getvalue()


def sao_luu_dinh_ky(gui):
    """Gọi gui() mỗi tuần một lần, kể cả khi web khởi động lại nhiều lần hoặc hai máy chủ cùng chạy. True nếu vừa gửi."""
    nay = date.today()
    han = (nay + timedelta(days=7)).isoformat()      # ngày trong tương lai nên con_luot_dat_lai không dọn mất dòng này
    if _chay("SELECT 1 FROM luot_dat_lai WHERE ai = 'sao-luu' AND ngay > ?", nay.isoformat()):
        return False
    if not _chay("INSERT INTO luot_dat_lai (ai, ngay, so) VALUES ('sao-luu', ?, 1) ON CONFLICT (ai, ngay) DO NOTHING RETURNING so", han):
        return False
    try:
        gui()
    except Exception:
        _chay("DELETE FROM luot_dat_lai WHERE ai = 'sao-luu' AND ngay = ?", han)        # mai thử lại
        raise
    return True


def khoi_phuc(cac_dong):
    """Nạp bản sao lưu vào cơ sở dữ liệu chưa có tài khoản nào, tất cả trong một giao dịch. Trả về số dòng."""
    so = 0
    if tat_ca('SELECT id FROM nguoi_dung LIMIT 1'):
        raise ValueError('Cơ sở dữ liệu đã có tài khoản. Chỉ khôi phục vào cơ sở dữ liệu trống.')
    with _ket_noi() as c:
        for dong in cac_dong:
            o = json.loads(dong)
            if o['bang'] not in BANG or not all(re.fullmatch(r'[a-z_]+', cot) for cot in o['dong']):
                raise ValueError('Tệp sao lưu không hợp lệ.')
            c.execute(_dau_hoi(f"INSERT INTO {o['bang']} ({', '.join(o['dong'])}) VALUES ({', '.join('?' * len(o['dong']))})"), tuple(o['dong'].values()))
            so += 1
        if tai_khoan._ho:                            # PostgreSQL: mã tự tăng phải nhảy qua các mã vừa nạp
            for bang in ('nguoi_dung', 'lich_hoc', 'bai_viet', 'bao_loi'):
                c.execute(f"SELECT setval(pg_get_serial_sequence('{bang}', 'id'), COALESCE(MAX(id), 0) + 1, false) FROM {bang}")
    return so


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] != 'khoi-phuc':
        sys.exit(__doc__)
    with open(sys.argv[2], encoding='utf-8') as tep:
        print('Đã khôi phục', khoi_phuc(tep), 'dòng.')
