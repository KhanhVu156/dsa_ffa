"""Tài khoản người học: cơ sở dữ liệu, mật khẩu, tiến trình học và email đặt lại mật khẩu.

Có DATABASE_URL thì dùng PostgreSQL (Render miễn phí xoá ổ đĩa mỗi lần web ngủ), không có thì dùng tệp SQLite.
"""
import base64
import hashlib
import html
import json
import logging
import os
import re
import secrets
import sqlite3
import threading
import time
import urllib.parse
import urllib.request
from contextlib import closing, contextmanager
from datetime import datetime, timedelta, timezone
from functools import lru_cache

from werkzeug.security import check_password_hash, generate_password_hash

from mon import MUC

DATABASE = os.environ.get('DATABASE', 'history.db')


def _dia_chi_db(s):
    """Lấy đúng chuỗi kết nối dù người dùng dán cả dấu nháy, `psql '...'` hay `DATABASE_URL=...` như Neon hiển thị."""
    d = re.findall(r'''postgres(?:ql)?://[^\s'"<>]+''', s or '')
    return d[-1] if d else (s or '').strip()


DATABASE_URL = _dia_chi_db(os.environ.get('DATABASE_URL'))
BREVO_API_KEY = os.environ.get('BREVO_API_KEY')
EMAIL_GUI = os.environ.get('EMAIL_GUI')              # địa chỉ người gửi đã xác minh ở Brevo
MAX_DAT_LAI = 5                                      # số lần xin đặt lại mật khẩu (hoặc email xác nhận nhắc lịch) mỗi ngày của một email và của một IP

LOI_DB, TRUNG = (sqlite3.Error,), sqlite3.IntegrityError
_ho = None
if DATABASE_URL:
    import psycopg
    from psycopg.rows import dict_row
    from psycopg_pool import ConnectionPool
    LOI_DB += (psycopg.Error,)
    TRUNG = psycopg.errors.UniqueViolation
    # min_size=0: không giữ kết nối khi vắng khách để Neon được ngủ; check: bỏ kết nối đã chết sau khi Neon ngủ
    _ho = ConnectionPool(DATABASE_URL, min_size=0, max_size=5, max_idle=120, timeout=10, open=False,
                         check=ConnectionPool.check_connection,
                         kwargs={'row_factory': dict_row, 'prepare_threshold': None})


@contextmanager
def _ket_noi():
    if _ho:
        _ho.open()                                   # mở ở lần dùng đầu: luồng của pool không sống qua fork khi gunicorn chạy --preload
        with _ho.connection() as c:
            yield c
    else:
        with closing(sqlite3.connect(DATABASE)) as c, c:
            c.row_factory = sqlite3.Row
            yield c


def vi_sao_khong_noi(url=None):
    """Lý do thật khi không nối được database, để ghi vào log. Không bao giờ in mật khẩu hay cả chuỗi kết nối."""
    if not (url := url or DATABASE_URL):
        return None
    import psycopg
    try:
        p = psycopg.conninfo.conninfo_to_dict(url)
    except psycopg.Error:
        return 'DATABASE_URL không đúng dạng postgresql://người_dùng:mật_khẩu@máy_chủ/tên_database'
    mk = p.get('password') or ''
    if not mk or set(mk) == {'*'}:
        return 'DATABASE_URL thiếu mật khẩu hoặc mật khẩu là các dấu *. Ở Neon bấm Show password rồi chép lại.'
    try:
        psycopg.connect(url, connect_timeout=5).close()
    except psycopg.Error as e:
        return f"máy chủ {p.get('host')}, người dùng {p.get('user')}: {str(e).replace(mk, '***').strip()}"


@lru_cache(maxsize=1)
def _tao_bang():
    ma = 'SERIAL PRIMARY KEY' if _ho else 'INTEGER PRIMARY KEY AUTOINCREMENT'
    with _ket_noi() as c:
        c.execute(f"""CREATE TABLE IF NOT EXISTS nguoi_dung
                      (id {ma}, email TEXT NOT NULL UNIQUE, mat_khau TEXT NOT NULL,
                       tien_trinh TEXT NOT NULL DEFAULT '{{}}')""")
        c.execute(f"""CREATE TABLE IF NOT EXISTS lich_hoc
                      (id {ma}, nguoi_dung INTEGER NOT NULL, bat_dau BIGINT NOT NULL, truoc INTEGER NOT NULL,
                       chuong TEXT NOT NULL, lang TEXT NOT NULL)""")
        c.execute('CREATE TABLE IF NOT EXISTS nhac_lich (nguoi_dung INTEGER PRIMARY KEY)')    # người đã đồng ý nhận email nhắc
        c.execute(f'''CREATE TABLE IF NOT EXISTS bao_loi
                      (id {ma}, luc BIGINT NOT NULL, trang TEXT NOT NULL, noi_dung TEXT NOT NULL, lien_he TEXT NOT NULL)''')
        # da_xac_minh: lúc chủ email bấm liên kết trong thư, 0 là chưa; ten_hien rỗng: không hiện ở bảng xếp hạng và hỏi đáp
        # lan_cuoi: lần dùng gần nhất khi đang đăng nhập; so_nhac, nhac_luc: số email báo sắp xoá đã gửi và lúc gửi email cuối
        c.execute(f'''CREATE TABLE IF NOT EXISTS bai_viet
                      (id {ma}, cha INTEGER NOT NULL, nguoi_dung INTEGER NOT NULL, bai TEXT NOT NULL, noi_dung TEXT NOT NULL, luc BIGINT NOT NULL)''')
        c.execute('CREATE INDEX IF NOT EXISTS bai_viet_cha ON bai_viet (cha)')
        c.execute('''CREATE TABLE IF NOT EXISTS thanh_tich
                     (nguoi_dung INTEGER, khoa TEXT, diem INTEGER NOT NULL, luc BIGINT NOT NULL, PRIMARY KEY (nguoi_dung, khoa))''')
        c.execute('''CREATE TABLE IF NOT EXISTS loi_he_thong
                     (dau TEXT PRIMARY KEY, noi_dung TEXT NOT NULL, lan_dau BIGINT NOT NULL, lan_cuoi BIGINT NOT NULL, so INTEGER NOT NULL)''')
        co = () if _ho else {d['name'] for d in c.execute('PRAGMA table_info(nguoi_dung)')}
        for cot, kieu in (('lan_cuoi', 'BIGINT'), ('so_nhac', 'BIGINT'), ('nhac_luc', 'BIGINT'), ('da_xac_minh', 'BIGINT'), ('ten_hien', 'TEXT')):
            if cot not in co:
                c.execute(f"ALTER TABLE nguoi_dung ADD COLUMN {'IF NOT EXISTS ' if _ho else ''}{cot} {kieu} NOT NULL DEFAULT {0 if kieu == 'BIGINT' else chr(39) * 2}")
        c.execute("CREATE UNIQUE INDEX IF NOT EXISTS ten_hien_mot_nguoi ON nguoi_dung (LOWER(ten_hien)) WHERE ten_hien <> ''")
        # tài khoản có từ trước khi có cột này: bắt đầu tính từ bây giờ
        c.execute(_dau_hoi('UPDATE nguoi_dung SET lan_cuoi = ? WHERE lan_cuoi = 0'), (int(time.time()),))
        c.execute('CREATE TABLE IF NOT EXISTS luot_dat_lai (ai TEXT, ngay TEXT, so INTEGER NOT NULL, PRIMARY KEY (ai, ngay))')


def _dau_hoi(sql):
    return sql.replace('?', '%s') if _ho else sql


def tat_ca(sql, *gia_tri):
    """Chạy một câu SQL, trả về mọi dòng."""
    _tao_bang()
    with _ket_noi() as c:
        cur = c.execute(_dau_hoi(sql), gia_tri)
        return cur.fetchall() if cur.description else []


def _chay(sql, *gia_tri):
    """Chạy một câu SQL, trả về dòng đầu tiên hoặc None."""
    return next(iter(tat_ca(sql, *gia_tri)), None)


# ---------- Mật khẩu ----------
_luot_bam = threading.Semaphore(2)                   # mỗi lần băm scrypt tốn 32 MB, Render miễn phí chỉ có 512 MB


def _bam(mat_khau):
    with _luot_bam:
        return generate_password_hash(mat_khau, 'scrypt')


_khong_co = lru_cache(maxsize=1)(lambda: _bam('khong co tai khoan nay'))


def kiem_nhap(email, mat_khau):
    """Thông báo lỗi của email và mật khẩu mới, hoặc None."""
    if len(email) > 254 or not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', email):
        return 'Email không hợp lệ.'
    return kiem_mat_khau(mat_khau)


def kiem_mat_khau(mat_khau):
    return None if 8 <= len(mat_khau) <= 128 else 'Mật khẩu phải dài từ 8 đến 128 ký tự.'


def lay(ma):
    return _chay('SELECT * FROM nguoi_dung WHERE id = ?', ma)


def tim(email):
    return _chay('SELECT * FROM nguoi_dung WHERE email = ?', email)


def tao(email, mat_khau):
    """Tài khoản mới, hoặc None nếu email đã được dùng."""
    return _chay('INSERT INTO nguoi_dung (email, mat_khau, lan_cuoi) VALUES (?, ?, ?) ON CONFLICT (email) DO NOTHING RETURNING *',
                 email, _bam(mat_khau), int(time.time()))


def dang_nhap(email, mat_khau):
    nd = tim(email)
    return nd if dung_mat_khau(nd, mat_khau) else None


def dung_mat_khau(nd, mat_khau):
    bam = nd['mat_khau'] if nd else _khong_co()      # vẫn băm để thời gian trả lời không lộ email nào có tài khoản
    with _luot_bam:
        return check_password_hash(bam, mat_khau) and nd is not None


def xac_minh(ma, email_cu, email_moi):
    """Chủ email_moi vừa bấm liên kết: ghi đã xác minh, đổi email nếu khác. False nếu liên kết đã cũ hoặc email_moi thuộc tài khoản khác."""
    try:
        return _chay('UPDATE nguoi_dung SET email = ?, da_xac_minh = ? WHERE id = ? AND email = ? RETURNING id',
                     email_moi, int(time.time()), ma, email_cu) is not None
    except TRUNG:
        return False


KHONG_MAT_KHAU = 'google:'                           # tài khoản vào bằng Google: phần sau là chuỗi ngẫu nhiên, không khớp mật khẩu nào


def vao_bang_google(email):
    """Tài khoản của email đã được Google xác nhận, tạo mới nếu chưa có."""
    nay, khong = int(time.time()), KHONG_MAT_KHAU + secrets.token_hex(16)
    nd = _chay('INSERT INTO nguoi_dung (email, mat_khau, lan_cuoi, da_xac_minh) VALUES (?, ?, ?, ?) ON CONFLICT (email) DO NOTHING RETURNING *', email, khong, nay, nay) or tim(email)
    if nd and not nd['da_xac_minh']:
        # Người khác có thể đã đăng ký trước bằng email này: bỏ mật khẩu cũ để họ không vào chung được
        nd = _chay('UPDATE nguoi_dung SET mat_khau = ?, da_xac_minh = ? WHERE id = ? RETURNING *', khong, nay, nd['id'])
    return nd


def doi_mat_khau(ma, mat_khau):
    return _chay('UPDATE nguoi_dung SET mat_khau = ? WHERE id = ? RETURNING *', _bam(mat_khau), ma)


def con_luot_dat_lai(ai, toi_da=MAX_DAT_LAI):
    """Đếm thêm một lần xin đặt lại mật khẩu; False nếu hôm nay (giờ Việt Nam) đã quá toi_da.
    Đếm trong cơ sở dữ liệu vì bộ nhớ mất mỗi lần Render cho web ngủ."""
    ngay = datetime.now(timezone(timedelta(hours=7))).date().isoformat()
    _chay('DELETE FROM luot_dat_lai WHERE ngay < ?', ngay)
    return _chay('INSERT INTO luot_dat_lai (ai, ngay, so) VALUES (?, ?, 1) '
                 'ON CONFLICT (ai, ngay) DO UPDATE SET so = luot_dat_lai.so + 1 RETURNING so', ai, ngay)['so'] <= toi_da


def dau(nd):
    """Dấu của mật khẩu hiện tại: đổi mật khẩu là mọi phiên và liên kết đặt lại cũ hết hiệu lực."""
    return hashlib.sha256(nd['mat_khau'].encode()).hexdigest()[:16]


# ---------- Xoá tài khoản, tài khoản bỏ không ----------
NGAY = 86400
# Sau 23 ngày không đăng nhập gửi email thứ nhất, 6 ngày sau gửi email thứ hai, thêm 1 ngày nữa mới xoá.
# Mỗi mốc tính từ lúc email trước gửi xong, nên web ngủ hay lỗi gửi thư chỉ làm việc xoá chậm lại.
NGAY_BAO, NGAY_NHAC_LAI, NGAY_CUOI = 23, 6, 1
NGAY_BO_KHONG = NGAY_BAO + NGAY_NHAC_LAI + NGAY_CUOI
NGAY_KHONG_TOI = 180                                 # thư báo không tới nơi (email gõ sai, hộp thư đầy): chờ tới ngày này mới xoá
MAX_THU_DON = 100                                    # số email báo xoá mỗi ngày, chừa phần còn lại của 300 email Brevo cho việc khác


def xoa(ma, dieu_kien='', *gia_tri):
    """Xoá tài khoản cùng lịch học, thành tích, bài viết của nó trong một giao dịch. True nếu đã xoá."""
    _tao_bang()
    with _ket_noi() as c:
        if not c.execute(_dau_hoi(f'DELETE FROM nguoi_dung WHERE id = ? {dieu_kien} RETURNING id'), (ma, *gia_tri)).fetchall():
            return False
        c.execute(_dau_hoi('DELETE FROM bai_viet WHERE cha IN (SELECT id FROM bai_viet WHERE nguoi_dung = ?)'), (ma,))
        for bang in ('lich_hoc', 'nhac_lich', 'thanh_tich', 'bai_viet'):
            c.execute(_dau_hoi(f'DELETE FROM {bang} WHERE nguoi_dung = ?'), (ma,))
    return True


def ghi_hoat_dong(nd):
    """Mỗi ngày ghi nhiều nhất một lần để không đánh thức cơ sở dữ liệu ở từng trang; đang bị báo xoá thì ghi ngay."""
    nay = int(time.time())
    if nay - nd['lan_cuoi'] > NGAY or nd['so_nhac']:
        _chay('UPDATE nguoi_dung SET lan_cuoi = ?, so_nhac = 0, nhac_luc = 0 WHERE id = ?', nay, nd['id'])


def don_bo_khong(gui, bay_gio, da_toi):
    """Báo trước hai lần bằng email rồi mới xoá tài khoản bỏ không. da_toi(nd): thư báo đã tới hộp thư chưa. gui(nd, số ngày còn lại) ném lỗi nếu gửi hỏng."""
    nay = int(bay_gio)
    for so, tu, cho, con in ((0, 'lan_cuoi', NGAY_BAO, NGAY_NHAC_LAI + NGAY_CUOI), (1, 'nhac_luc', NGAY_NHAC_LAI, NGAY_CUOI)):
        for nd in tat_ca(f'SELECT * FROM nguoi_dung WHERE so_nhac = ? AND {tu} <= ? ORDER BY lan_cuoi LIMIT ?', so, nay - cho * NGAY, MAX_THU_DON):
            if not con_luot_dat_lai('don-tai-khoan', MAX_THU_DON):
                break
            # Gửi xong mới ghi: thà gửi trùng còn hơn xoá một tài khoản chưa được báo. lan_cuoi đổi nghĩa là chủ vừa quay lại
            try:
                gui(nd, con)
            except Exception:                        # địa chỉ hỏng không được chặn những người sau; chưa báo được thì chưa xoá
                logging.exception('Không gửi được email báo xoá tài khoản')
                continue
            _chay('UPDATE nguoi_dung SET so_nhac = ?, nhac_luc = ? WHERE id = ? AND so_nhac = ? AND lan_cuoi = ?', so + 1, nay, nd['id'], so, nd['lan_cuoi'])
    han = (nay - NGAY_BO_KHONG * NGAY, nay - NGAY_CUOI * NGAY)
    return sum(xoa(nd['id'], 'AND so_nhac = 2 AND lan_cuoi <= ? AND nhac_luc <= ?', *han)
               for nd in tat_ca('SELECT * FROM nguoi_dung WHERE so_nhac = 2 AND lan_cuoi <= ? AND nhac_luc <= ? ORDER BY lan_cuoi LIMIT 200', *han)
               if nd['lan_cuoi'] <= nay - NGAY_KHONG_TOI * NGAY or da_toi(nd))


# ---------- Báo lỗi nội dung ----------
def them_bao_loi(trang, noi_dung, lien_he):
    ma = _chay('INSERT INTO bao_loi (luc, trang, noi_dung, lien_he) VALUES (?, ?, ?, ?) RETURNING id', int(time.time()), trang, noi_dung, lien_he)['id']
    _chay('DELETE FROM bao_loi WHERE id <= ?', ma - 500)     # chỉ giữ 500 tin mới nhất


# ---------- Tiến trình học: {khoá bài: {xong, luc, dung, tong}} ----------
def _so(x):
    return x if type(x) is int and 0 <= x < 2 ** 53 else 0


def luu_tien_trinh(nd, moi):
    """Gộp như dongBo() trong static/js/tien_trinh.js: dấu đã học lấy lần bấm sau, điểm lấy bên làm nhiều câu hơn."""
    tt = json.loads(nd['tien_trinh'])
    for khoa, m in moi.items():
        if khoa not in MUC or not isinstance(m, dict):
            continue
        c = tt.setdefault(khoa, {})
        if _so(m.get('luc')) > c.get('luc', 0):
            c.update(xong=m.get('xong') is True, luc=m['luc'])
        if _so(m.get('tong')) > c.get('tong', 0):
            c.update(dung=min(_so(m.get('dung')), m['tong']), tong=m['tong'])
    # Hai yêu cầu cùng lúc có thể đè nhau; trình duyệt vẫn giữ phần thiếu và gửi lại ở lần mở trang sau
    _chay('UPDATE nguoi_dung SET tien_trinh = ? WHERE id = ?', json.dumps(tt), nd['id'])


# ---------- Email ----------
def thu_da_toi(nd):
    """Brevo ghi nhận đã giao được thư cho email này kể từ lần báo cuối. Không hỏi được thì coi như chưa."""
    ngay = lambda luc: datetime.fromtimestamp(luc, timezone.utc).date().isoformat()
    hoi = urllib.parse.urlencode({'limit': 1, 'email': nd['email'], 'event': 'delivered', 'startDate': ngay(nd['nhac_luc']), 'endDate': ngay(time.time())})
    yc = urllib.request.Request('https://api.brevo.com/v3/smtp/statistics/events?' + hoi, headers={'api-key': BREVO_API_KEY, 'accept': 'application/json'})
    try:
        with urllib.request.urlopen(yc, timeout=15) as r:
            return bool(json.load(r).get('events'))
    except (OSError, ValueError):
        logging.exception('Không hỏi được Brevo thư báo xoá đã tới chưa')
        return False


def than_email(tieu_de, loi_dan, lien_ket, chan=None, nut='Mở trang'):
    """HTML của thư, cùng màu với trang web. Bảng và style nội tuyến vì nhiều ứng dụng thư bỏ thẻ <style>, flex và SVG."""
    url, ten = html.escape(lien_ket), 'IT - Electrical Engineering FFA'
    goc = html.escape('/'.join(lien_ket.split('/')[:3]))
    doan = ''.join(f'<p style="margin:0 0 14px;color:{"#3a3a3c" if i == 0 else "#6b6b6d"};font-size:{16 if i == 0 else 14}px;line-height:1.6">{html.escape(d)}</p>'
                   for i, d in enumerate(loi_dan.split('\n')))
    cuoi = f'<p style="margin:12px 0 0"><a href="{html.escape(chan[1])}" style="color:#007a5e">{html.escape(chan[0])}</a></p>' if chan else ''
    return f'''<!DOCTYPE html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><meta name="color-scheme" content="light"></head>
<body style="margin:0;padding:0;background:#f7f7f7">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f7f7f7;font-family:Inter,'Segoe UI',Roboto,Arial,sans-serif"><tr><td align="center" style="padding:32px 12px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:560px;background:#ffffff;border:1px solid #e5e5e5;border-radius:16px;border-collapse:separate;overflow:hidden">
<tr><td bgcolor="#0a0a0a" style="padding:18px 28px;background:#0a0a0a;border-bottom:3px solid #00d4a4;border-radius:15px 15px 0 0"><a href="{goc}/" style="color:#ffffff;font-size:15px;font-weight:600;text-decoration:none"><img src="{goc}/static/icon.png" width="32" height="32" alt="" style="vertical-align:middle;border:0;border-radius:7px;margin-right:12px">{ten}</a></td></tr>
<tr><td style="padding:32px 28px 28px">
<h1 style="margin:0 0 16px;color:#0a0a0a;font-size:24px;line-height:1.3;font-weight:600">{html.escape(tieu_de)}</h1>
{doan}
<table role="presentation" cellpadding="0" cellspacing="0" style="margin:24px 0"><tr><td bgcolor="#00d4a4" style="background:#00d4a4;border-radius:999px"><a href="{url}" style="display:inline-block;padding:13px 28px;color:#0a0a0a;font-size:15px;font-weight:600;text-decoration:none">{html.escape(nut)}</a></td></tr></table>
<p style="margin:0;font-size:12px;line-height:1.5;word-break:break-all"><a href="{url}" style="color:#007a5e">{url}</a></p>
</td></tr>
<tr><td style="padding:18px 28px;border-top:1px solid #e5e5e5;color:#6b6b6d;font-size:12px;line-height:1.5">{ten}{cuoi}</td></tr>
</table></td></tr></table></body></html>'''

def gui_email(den, tieu_de, loi_dan, lien_ket, chan=None, nut='Mở trang', tep=None):
    """Gửi qua API HTTPS của Brevo vì Render miễn phí chặn các cổng SMTP. chan: (chữ, liên kết) nhỏ ở cuối thư; tep: (tên, byte) đính kèm."""
    than = {'sender': {'email': EMAIL_GUI, 'name': 'IT - Electrical Engineering FFA'}, 'to': [{'email': den}], 'subject': tieu_de,
            'htmlContent': than_email(tieu_de, loi_dan, lien_ket, chan, nut),
            'textContent': '\n\n'.join([loi_dan, lien_ket] + ([': '.join(chan)] if chan else []))}
    if tep:
        than['attachment'] = [{'name': tep[0], 'content': base64.b64encode(tep[1]).decode()}]
    yc = urllib.request.Request('https://api.brevo.com/v3/smtp/email', json.dumps(than).encode(),
                                {'api-key': BREVO_API_KEY, 'content-type': 'application/json', 'accept': 'application/json'})
    urllib.request.urlopen(yc, timeout=60 if tep else 15).close()
