from flask import Flask, render_template, request, jsonify, g, Response, redirect, url_for, session, abort
import gzip
import hashlib
import hmac
import ipaddress
import json
import logging
import random
import re
import secrets
import sqlite3
import threading
import time
import urllib.request
import base64
import csv
import io
import os
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urlencode

# NÂNG CẤP: Thư viện Cache phân tán và Quản lý biến môi trường
from flask_caching import Cache
from dotenv import load_dotenv
from markupsafe import escape
from itsdangerous import BadData, URLSafeSerializer, URLSafeTimedSerializer

# Tự động nạp các biến từ file .env (chứa link Redis Upstash)
load_dotenv()

import cong_dong
import huong_dan
import lich_hoc
import mach_ic
import tai_khoan
import tinh_toan
import van_hanh
from logic import (so_chinh_hop, liet_ke_chinh_hop, 
                   liet_ke_chinh_hop_co_trace,
                   kiem_tra_tinh_dung, sinh_ke_tiep_chinh_hop_generator,
                   lay_phan_tu_cua_trang)
from mon import CHUONG_TAT, KHOA_TIENG_ANH, MON, MON_CUA_BAI, MUC, TEN_TRANG
from thuat_toan import DANH_MUC
from thuat_toan import ctf
from thuat_toan.bai_tap import BAI_TAP, BAI_THEO_NHOM, bo_test
from thuat_toan.bai_tap_tt import BAI_THEO_BAI_HOC
from thuat_toan.ctf import CTF, NHOM_CTF
from thuat_toan.bai_giang import BAI_GIANG, buoc_ghi_san, cac_ham, ma_khac, ma_nguon
from thuat_toan.cau_hoi import tao_cau_hoi
from thuat_toan.dich import dich, dich_ma
from thuat_toan.lo_trinh import CAN_HOC, LO_TRINH
from thuat_toan.ma_gia import MA_GIA
from tieng_anh_ky_su import BAI as TIENG_ANH

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 64 * 1024        # không trang nào cần gửi lên nhiều hơn
app.config['CACHE_THRESHOLD'] = 300                # số mục tối đa của SimpleCache, để RAM không phình theo số địa chỉ lạ
DATABASE = os.environ.get('DATABASE', 'history.db')
TREN_RENDER = 'RENDER' in os.environ

app.secret_key = os.environ.get('SECRET_KEY') or secrets.token_hex(32)      # không đặt: khởi động lại là phải đăng nhập lại
app.config.update(SESSION_COOKIE_SAMESITE='Lax', SESSION_COOKIE_SECURE=TREN_RENDER,
                  PERMANENT_SESSION_LIFETIME=timedelta(days=30))
# Render thiếu một trong hai biến này thì tài khoản hoặc phiên sẽ mất mỗi lần web ngủ, nên ẩn hẳn phần tài khoản
_THIEU = [ten for ten in ('DATABASE_URL', 'SECRET_KEY') if TREN_RENDER and not os.environ.get(ten)]
app.config['TAI_KHOAN'] = not _THIEU
if _THIEU:
    print(f"⚠️ Tắt đăng ký / đăng nhập: chưa đặt {', '.join(_THIEU)}.")
LUU_KET_QUA = 24 * 3600                             # kết quả chỉ phụ thuộc dữ liệu nhập nên giữ được lâu

# ==============================================================================
# TƯ DUY KIẾN TRÚC: PHÂN TÁN BỘ NHỚ ĐỆM (DISTRIBUTED CACHING)
# - Mục tiêu: Giảm tải CPU cho Server khi nhiều user request cùng lúc.
# - Sử dụng Redis (Cloud) để lưu kết quả. Nếu mất kết nối Redis, tự động 
#   fallback về SimpleCache (RAM) để không làm sập ứng dụng.
# ==============================================================================
redis_url = os.environ.get('REDIS_URL')

try:
    if redis_url:
        app.config['CACHE_TYPE'] = 'RedisCache'
        app.config['CACHE_REDIS_URL'] = redis_url
        app.config['CACHE_DEFAULT_TIMEOUT'] = 600 # Cache tồn tại 10 phút
        cache = Cache(app)
        # Thử ping để kiểm tra kết nối tới Upstash
        cache.cache._write_client.ping() 
        print("✅ Đã kết nối thành công tới Redis Upstash!")
    else:
        raise ValueError("Không tìm thấy biến REDIS_URL")
except Exception as e:
    print(f"⚠️ Cảnh báo: Không thể kết nối Redis ({e}). Chuyển sang dùng RAM (SimpleCache).")
    app.config['CACHE_TYPE'] = 'SimpleCache'
    cache = Cache(app)

# ==============================================================================
# QUẢN LÝ DATABASE SQLITE
# ==============================================================================
def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    with app.app_context():
        db = get_db()
        db.execute('''CREATE TABLE IF NOT EXISTS history 
                      (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                       n INTEGER, k INTEGER, so_luong INTEGER, 
                       co_rang_buoc INTEGER DEFAULT 0,
                       che_do TEXT DEFAULT 'hoc',
                       thoi_gian TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
        db.commit()

if not os.path.exists(DATABASE):
    init_db()

def luu_lich_su(n, k, so_luong, co_rang_buoc, che_do):
    db = get_db()
    try:
        # Tư duy: Nâng cấp schema nếu DB cũ chưa có cột
        db.execute('ALTER TABLE history ADD COLUMN co_rang_buoc INTEGER DEFAULT 0')
        db.execute('ALTER TABLE history ADD COLUMN che_do TEXT DEFAULT "hoc"')
    except sqlite3.OperationalError:
        pass
        
    db.execute('INSERT INTO history (n, k, so_luong, co_rang_buoc, che_do) VALUES (?, ?, ?, ?, ?)', 
               (n, k, so_luong, 1 if co_rang_buoc else 0, che_do))
    db.execute('DELETE FROM history WHERE id <= (SELECT MAX(id) FROM history) - 1000')   # tệp không lớn mãi
    db.commit()

# ==============================================================================
# THUẬT TOÁN PHÂN TRANG THÔNG MINH
# ==============================================================================
def get_pagination_range(current_page, total_pages, window=2):
    # Tư duy: Nếu tổng số trang ít, hiển thị toàn bộ. 
    # Nếu nhiều, chỉ hiển thị các trang xung quanh (window) + trang đầu/cuối.
    if total_pages <= (window * 2) + 5:
        return range(1, total_pages + 1)
        
    pages = set()
    pages.add(1)
    pages.add(total_pages)
    
    for i in range(max(1, current_page - window), min(total_pages, current_page + window) + 1):
        pages.add(i)
        
    sorted_pages = sorted(list(pages))
    result = []
    for i, p in enumerate(sorted_pages):
        if i > 0 and p - sorted_pages[i-1] > 1:
            result.append("...") # Chèn dấu ... nếu có khoảng trống
        result.append(p)
    return result

# ==============================================================================
# TƯ DUY CACHE LỚP LOGIC: BỌC HÀM TÍNH TOÁN NẶNG BẰNG MEMOIZE
# - Hàm `lay_phan_tu_cua_trang` dùng kỹ thuật Unranking, tốn O(k*n) để tính.
# - Sử dụng `memoize` để lưu kết quả theo bộ tham số (n, k, page, per_page).
# ==============================================================================
@cache.memoize(timeout=600)
def get_cached_page_data(n, k, page, per_page):
    return lay_phan_tu_cua_trang(n, k, page, per_page)

# ==============================================================================
# TẢI VÀ BẢO MẬT
# ==============================================================================
# Tiêu đề mang địa chỉ thật của khách, chỉ đặt khi có proxy phía trước tự ghi nó: Render đứng sau Cloudflare
# (CF-Connecting-IP), Docker đứng sau nginx (X-Real-IP). Không dùng X-Forwarded-For vì khách giả được phần đầu.
IP_HEADER = os.environ.get('IP_HEADER') or ('CF-Connecting-IP' if TREN_RENDER else None)

def ip_khach():
    return (IP_HEADER and request.headers.get(IP_HEADER)) or request.remote_addr

def mang_khach():
    """IP của khách; IPv6 lấy cả dải /64 vì một người đổi được địa chỉ tuỳ ý trong dải đó."""
    ip = ip_khach()
    return str(ipaddress.ip_network(f'{ip}/64', strict=False)) if ':' in ip else ip

def tinh(ham, *doi_so):
    return tinh_toan.tinh(ip_khach(), ham, *doi_so)

def tinh_co_luu(ham, *doi_so):
    """Như tinh() nhưng lưu đệm cả kết quả lẫn lỗi do dữ liệu nhập. Khoá chỉ gồm các đối số thật sự được dùng."""
    if not tinh_toan.BAT:
        return ham(*doi_so)
    khoa = 'tinh:' + hashlib.sha256(repr((ham.__name__, doi_so)).encode()).hexdigest()
    try:
        co = cache.get(khoa)
    except Exception:                               # Redis mất kết nối: tính lại, không làm hỏng trang
        app.logger.warning('Không đọc được bộ nhớ đệm')
        co = None
    if co is None:
        try:
            co = tinh(ham, *doi_so), None
        except ValueError as e:
            co = None, str(e)
        try:
            cache.set(khoa, co, timeout=LUU_KET_QUA)
        except Exception:
            app.logger.warning('Không ghi được bộ nhớ đệm')
    if co[1] is not None:
        raise ValueError(co[1])
    return co[0]

def tham_so(khoa):
    """Chỉ lấy các tham số bài này khai báo và khác giá trị mặc định, để cùng một dữ liệu luôn trúng một ô nhớ đệm."""
    return tuple((ten, request.args[ten]) for ten, _, mac_dinh in DANH_MUC[khoa][3]
                 if ten in request.args and request.args[ten].replace("\r\n", "\n") != str(mac_dinh))

@app.before_request
def chan_gui_don_dap():
    g.nonce = secrets.token_urlsafe(16)
    if tinh_toan.BAT and request.endpoint != 'static':
        tinh_toan.tru(ip_khach(), tinh_toan.GIA_YEU_CAU)
    # Chống giả mạo yêu cầu (CSRF): trình duyệt tự ghi tiêu đề này, trang khác không sửa được
    if request.method == 'POST' and request.headers.get('Sec-Fetch-Site', 'same-origin') not in ('same-origin', 'none'):
        abort(403)
    if request.endpoint in TRANG_TAI_KHOAN and not app.config['TAI_KHOAN']:
        abort(404)

CDN_MAY_CHAY = {'/static/js/chay_python.js': 'https://cdn.jsdelivr.net/pyodide/',
                '/static/js/chay_c.js': 'https://cdn.jsdelivr.net/npm/@yowasp/clang@22.0.0-git20695-13/gen/'}

@app.after_request
def tieu_de_bao_mat(tra_loi):
    tra_loi.headers['Content-Security-Policy'] = (
        f"default-src 'self'; script-src 'self' 'nonce-{g.get('nonce', '')}'; style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'")
    cdn = CDN_MAY_CHAY.get(request.path)
    if cdn:                                             # worker có CSP riêng: mã người học chạy ở đây, chỉ nối được tới CDN của máy chạy đó
        tra_loi.headers['Content-Security-Policy'] = f"default-src 'none'; script-src {cdn} 'wasm-unsafe-eval'; connect-src {cdn}"
    tra_loi.headers['X-Content-Type-Options'] = 'nosniff'
    tra_loi.headers['Referrer-Policy'] = 'same-origin'
    if tra_loi.mimetype == 'text/html' and session.get('uid'):
        tra_loi.headers['Cache-Control'] = 'no-store'                       # trang có email và tiến trình của một người
    return tra_loi

@app.errorhandler(tinh_toan.QuaTai)
def qua_tai(e):
    chu = dich({429: 'Bạn gửi quá nhiều yêu cầu. Hãy chờ vài giây rồi thử lại.',
                503: 'Máy chủ đang bận. Hãy thử lại sau vài giây.'}[e.ma], ngon_ngu())
    tra_loi = jsonify({'error': chu}) if request.path.startswith('/api/') else Response(chu, mimetype='text/plain')
    return tra_loi, e.ma, {'Retry-After': '5'}

def loi_co_so_du_lieu(e):
    app.logger.exception('Lỗi cơ sở dữ liệu')
    return qua_tai(tinh_toan.QuaTai(503))

for _loi in tai_khoan.LOI_DB:
    app.register_error_handler(_loi, loi_co_so_du_lieu)

@app.url_defaults
def phien_ban_tep_tinh(endpoint, gia_tri):
    """Thêm ?v=<lần sửa cuối> vào tệp tĩnh để trình duyệt giữ được một năm mà vẫn nhận bản mới."""
    if endpoint == 'static' and 'v' not in gia_tri:
        try:
            gia_tri['v'] = int(os.stat(os.path.join(app.static_folder, gia_tri['filename'])).st_mtime)
        except OSError:
            pass
    if endpoint == 'api_trace':                     # mã bài đổi thì địa chỉ đổi, trình duyệt không dùng lại bước cũ
        gia_tri.setdefault('v', BAN_BAI_HOC)

BAN_BAI_HOC = int(max(tep.stat().st_mtime for tep in Path(__file__).with_name('thuat_toan').rglob('*.*')))

app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 365 * 24 * 3600

# ==============================================================================
# LUỒNG XỬ LÝ CHÍNH (CONTROLLER)
# ==============================================================================
def ngon_ngu():
    """Ngôn ngữ của trang: ?lang= trước, rồi tới cookie. API chỉ xem ?lang= vì kết quả được cache theo query string."""
    chon = request.args.get('lang')
    if chon is None and not request.path.startswith('/api/'):
        chon = request.cookies.get('lang')
    return 'en' if chon == 'en' else 'vi'

@app.after_request
def nho_ngon_ngu(tra_loi):
    if request.args.get('lang') in ('vi', 'en') and tra_loi.mimetype == 'text/html':
        tra_loi.set_cookie('lang', request.args['lang'], max_age=365 * 24 * 3600, samesite='Lax')
    return tra_loi

@app.context_processor
def ngu_canh_ngon_ngu():
    lang = ngon_ngu()
    doi = urlencode({**request.args, 'lang': 'vi' if lang == 'en' else 'en'})
    return {'lang': lang, 'ten_trang': TEN_TRANG, 'mon': MON, 'muc_hoc': muc_hoc, 't': lambda s: dich(s, lang), 'doi_ngon_ngu': lambda: f"{request.path}?{doi}"}

# ==============================================================================
# TÀI KHOẢN
# ==============================================================================
TRANG_TAI_KHOAN = {'dang_ky', 'dang_nhap', 'dang_xuat', 'quen_mat_khau', 'dat_lai_mat_khau', 'api_tien_trinh', 'trang_lich_hoc', 'nhac_lich', 'tai_khoan_cua_toi', 'giu_tai_khoan',
                   'xac_minh', 'vao_google', 'google_ve', 'bang_xep_hang', 'hoi_dap', 'chu_de', 'xoa_bai_viet', 'quan_tri'}
HAN_DAT_LAI = 3600                                  # giây hiệu lực của liên kết đặt lại mật khẩu
ky_dat_lai = URLSafeTimedSerializer(app.secret_key, salt='dat-lai-mat-khau')
ky_nhac_lich = URLSafeSerializer(app.secret_key, salt='nhac-lich')
ky_giu = URLSafeTimedSerializer(app.secret_key, salt='giu-tai-khoan')
ky_xac_minh = URLSafeTimedSerializer(app.secret_key, salt='xac-minh')
GOOGLE_ID, GOOGLE_SECRET = os.environ.get('GOOGLE_CLIENT_ID'), os.environ.get('GOOGLE_CLIENT_SECRET')     # thiếu thì ẩn nút Google
QUAN_TRI = os.environ.get('QUAN_TRI', '').strip().lower()       # email của người quản trị; phải là tài khoản đã xác minh

def nguoi_dung():
    """Người đang đăng nhập hoặc None."""
    if 'nguoi_dung' not in g:
        nd = tai_khoan.lay(session['uid']) if session.get('uid') else None
        g.nguoi_dung = nd if nd and tai_khoan.dau(nd) == session.get('dau') else None
        if g.nguoi_dung:
            tai_khoan.ghi_hoat_dong(nd)
    return g.nguoi_dung

@app.context_processor
def ngu_canh_tai_khoan():
    bien = {'co_tai_khoan': app.config['TAI_KHOAN'], 'nguoi_dung': None, 'dong_bo': None, 'co_google': bool(GOOGLE_ID and GOOGLE_SECRET), 'nhac_xac_minh': False}
    if app.config['TAI_KHOAN']:
        try:
            nd = bien['nguoi_dung'] = nguoi_dung()
            bien['nhac_xac_minh'] = bool(nd and not nd['da_xac_minh'] and gui_thu_duoc())
            bien['dong_bo'] = {'id': nd['id'], 'tien_trinh': json.loads(nd['tien_trinh']),
                               'url': url_for('api_tien_trinh')} if nd else {'id': None}
        except tai_khoan.LOI_DB:                    # vẫn cho học như khách; không có dong_bo nên trình duyệt giữ nguyên tiến trình
            app.logger.exception('Không đọc được tài khoản')
    return bien

def vao_tai_khoan(nd):
    tai_khoan.ghi_hoat_dong(nd)
    session.clear()
    session.permanent = True
    session.update(uid=nd['id'], dau=tai_khoan.dau(nd))
    return redirect(url_for('index'))

def han_che(ten, gia):
    if tinh_toan.BAT:
        tinh_toan.tru(ten, gia)

def o_email():
    return request.form.get('email', '').strip().lower()

def trang_tai_khoan(trang, tieu_de, nut, loi=None, thong_bao=None):
    return render_template('tai_khoan.html', trang=trang, tieu_de=tieu_de, nut=nut, loi=loi, thong_bao=thong_bao,
                           ngay=tai_khoan.NGAY_BO_KHONG, email=o_email()), 400 if loi else 200

@app.route('/dang-ky', methods=['GET', 'POST'])
def dang_ky():
    loi = None
    if request.method == 'POST':
        han_che(ip_khach(), 1)
        email, mat_khau = o_email(), request.form.get('mat_khau', '')
        loi = tai_khoan.kiem_nhap(email, mat_khau)
        if not loi:
            nd = tai_khoan.tao(email, mat_khau)
            if nd:
                gui_xac_minh(nd, email)
                return vao_tai_khoan(nd)
            loi = 'Email này đã có tài khoản. Hãy đăng nhập.'
    return trang_tai_khoan('dang_ky', 'Đăng ký', 'Tạo tài khoản', loi)

@app.route('/dang-nhap', methods=['GET', 'POST'])
def dang_nhap():
    loi = None
    if request.method == 'POST':
        email, mat_khau = o_email()[:254], request.form.get('mat_khau', '')[:129]
        han_che(ip_khach(), 1)
        han_che(('dang-nhap', ip_khach(), email), 6)            # dò mật khẩu một tài khoản: 10 lần rồi 5 lần mỗi phút
        nd = tai_khoan.dang_nhap(email, mat_khau)
        if nd:
            return vao_tai_khoan(nd)
        loi = 'Email hoặc mật khẩu không đúng.'
    return trang_tai_khoan('dang_nhap', 'Đăng nhập', 'Đăng nhập', loi)

@app.route('/dang-xuat', methods=['POST'])
def dang_xuat():
    session.clear()
    return redirect(url_for('index'))

def cau_hinh_email():
    """(địa chỉ gốc của trang hoặc None, có gửi được email không)."""
    # Không lấy tên miền từ tiêu đề Host khi gửi email: kẻ gian giả Host sẽ khiến liên kết trỏ về trang của chúng
    goc = os.environ.get('DIA_CHI_WEB') or os.environ.get('RENDER_EXTERNAL_URL')
    return goc and goc.rstrip('/'), bool(goc and tai_khoan.BREVO_API_KEY and tai_khoan.EMAIL_GUI)

def gui_thu_duoc():
    return cau_hinh_email()[1] or not TREN_RENDER              # máy phát triển in liên kết ra cửa sổ dòng lệnh

def gui_xac_minh(nd, email):
    """Gửi liên kết xác minh tới email (email hiện tại hoặc email muốn đổi sang). Trả về thông báo lỗi hoặc None."""
    if not gui_thu_duoc():
        return 'Trang web chưa cấu hình gửi email. Hãy liên hệ người quản trị.'
    if not (tai_khoan.con_luot_dat_lai('xac-minh:' + email) and tai_khoan.con_luot_dat_lai('xac-minh-ip:' + mang_khach(), 30)):
        return 'Bạn đã xin email xác minh quá nhiều lần hôm nay. Hãy thử lại vào ngày mai.'
    lang = ngon_ngu()
    duong_dan = url_for('xac_minh', ma=ky_xac_minh.dumps([nd['id'], nd['email'], email]), lang=lang)
    def gui():
        try:
            gui_hoac_in(email, dich('Xác minh email', lang), dich('Mở liên kết dưới đây và bấm nút để xác minh email này cho tài khoản học thuật toán. '
                        'Nếu bạn không đăng ký, hãy bỏ qua email này.', lang), duong_dan)
        except Exception:
            app.logger.exception('Không gửi được email xác minh')
    threading.Thread(target=gui, args=()).start()

@app.route('/xac-minh', methods=['GET', 'POST'])
def xac_minh():
    try:
        uid, cu, moi = ky_xac_minh.loads(request.args.get('ma', ''), max_age=7 * tai_khoan.NGAY)
        nd = tai_khoan.lay(uid)
    except BadData:
        nd = None
    trang = lambda **bien: render_template('nhac_lich.html', tieu_de='Xác minh email', **bien)
    if not nd or nd['email'] != cu or request.method == 'POST' and not tai_khoan.xac_minh(uid, cu, moi):
        return trang(hong=True, chu='Liên kết đã hết hạn, đã được dùng hoặc email đã thuộc tài khoản khác.'), 400
    if request.method == 'POST':
        g.pop('nguoi_dung', None)
        return trang(email=moi, chu='Đã xác minh email:')
    return trang(email=moi, chu='Xác nhận đây là email của bạn:', nut='Xác minh email')

# ---------- Đăng nhập bằng Google (OpenID Connect, luồng authorization code) ----------
def dia_chi_ve_google():
    return (cau_hinh_email()[0] or request.host_url.rstrip('/')) + url_for('google_ve')

@app.route('/google')
def vao_google():
    if not (GOOGLE_ID and GOOGLE_SECRET):
        abort(404)
    session['google'] = [secrets.token_urlsafe(16), secrets.token_urlsafe(16)]
    return redirect('https://accounts.google.com/o/oauth2/v2/auth?' + urlencode({
        'client_id': GOOGLE_ID, 'redirect_uri': dia_chi_ve_google(), 'response_type': 'code', 'scope': 'openid email',
        'state': session['google'][0], 'nonce': session['google'][1], 'prompt': 'select_account'}))

def doi_ma_google(ma):
    """Đổi mã lấy thông tin trong id_token. Token đến thẳng từ Google qua HTTPS nên không cần kiểm tra lại chữ ký."""
    than = urlencode({'code': ma, 'client_id': GOOGLE_ID, 'client_secret': GOOGLE_SECRET, 'redirect_uri': dia_chi_ve_google(), 'grant_type': 'authorization_code'})
    with urllib.request.urlopen('https://oauth2.googleapis.com/token', than.encode(), timeout=10) as r:
        phan = json.load(r)['id_token'].split('.')[1]
    return json.loads(base64.urlsafe_b64decode(phan + '=' * (-len(phan) % 4)))

@app.route('/google/ve')
def google_ve():
    trang_thai, nonce = session.pop('google', None) or (None, None)
    if not (GOOGLE_ID and GOOGLE_SECRET):
        abort(404)
    han_che(ip_khach(), 1)
    loi = 'Không đăng nhập được bằng Google. Hãy thử lại.'
    if not trang_thai or not hmac.compare_digest(trang_thai.encode(), request.args.get('state', '').encode()) or 'code' not in request.args:
        return trang_tai_khoan('dang_nhap', 'Đăng nhập', 'Đăng nhập', loi)
    try:
        nguoi = doi_ma_google(request.args['code'])
        dung = (nguoi['aud'] == GOOGLE_ID and nguoi['iss'] in ('https://accounts.google.com', 'accounts.google.com')
                and nguoi['nonce'] == nonce and nguoi['exp'] > time.time() and nguoi['email_verified'] is True)
        email = nguoi['email'].strip().lower()
    except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError):
        app.logger.warning('Google từ chối đăng nhập', exc_info=True)
        dung = False
    return vao_tai_khoan(tai_khoan.vao_bang_google(email)) if dung else trang_tai_khoan('dang_nhap', 'Đăng nhập', 'Đăng nhập', loi)

def gui_lien_ket(email, lien_ket, lang):
    try:
        tai_khoan.gui_email(email, dich('Đặt lại mật khẩu', lang), dich(
            'Mở liên kết dưới đây để đặt mật khẩu mới. Liên kết có hiệu lực trong 1 giờ. '
            'Nếu bạn không yêu cầu, hãy bỏ qua email này.', lang), lien_ket)
    except Exception:
        app.logger.exception('Không gửi được email đặt lại mật khẩu')

@app.route('/quen-mat-khau', methods=['GET', 'POST'])
def quen_mat_khau():
    loi = thong_bao = None
    goc, gui_duoc = cau_hinh_email()
    if request.method == 'POST':
        email = o_email()[:254]
        han_che(ip_khach(), 5)
        if TREN_RENDER and not gui_duoc:
            loi = 'Trang web chưa cấu hình gửi email. Hãy liên hệ người quản trị.'
        elif not (tai_khoan.con_luot_dat_lai('ip:' + mang_khach()) and tai_khoan.con_luot_dat_lai('email:' + email)):
            loi = 'Bạn đã yêu cầu đặt lại mật khẩu quá 5 lần hôm nay. Hãy thử lại vào ngày mai.'
            return trang_tai_khoan('quen', 'Quên mật khẩu', 'Gửi liên kết đặt lại', loi)[0], 429
        else:
            nd = tai_khoan.tim(email)
            if nd:
                duong_dan = url_for('dat_lai_mat_khau', ma=ky_dat_lai.dumps([nd['id'], tai_khoan.dau(nd)]))
                if gui_duoc:                                    # gửi ở luồng riêng: thời gian trả lời không lộ email có tài khoản
                    threading.Thread(target=gui_lien_ket, args=(email, goc + duong_dan, ngon_ngu())).start()
                else:
                    print(f"Chưa cấu hình email. Liên kết đặt lại mật khẩu: {request.host_url.rstrip('/')}{duong_dan}", flush=True)
            thong_bao = 'Nếu email này có tài khoản, bạn sẽ nhận được liên kết đặt lại mật khẩu trong vài phút. Hãy xem cả mục thư rác.'
    return trang_tai_khoan('quen', 'Quên mật khẩu', 'Gửi liên kết đặt lại', loi, thong_bao)

@app.route('/dat-lai-mat-khau', methods=['GET', 'POST'])
def dat_lai_mat_khau():
    try:
        uid, dau = ky_dat_lai.loads(request.args.get('ma', ''), max_age=HAN_DAT_LAI)
        nd = tai_khoan.lay(uid)
    except BadData:
        nd = None
    if not nd or tai_khoan.dau(nd) != dau:
        return trang_tai_khoan('quen', 'Quên mật khẩu', 'Gửi liên kết đặt lại', 'Liên kết đã hết hạn hoặc đã được dùng. Hãy yêu cầu liên kết mới.')
    loi = None
    if request.method == 'POST':
        han_che(ip_khach(), 1)
        mat_khau = request.form.get('mat_khau', '')
        loi = tai_khoan.kiem_mat_khau(mat_khau)
        if not loi:
            tai_khoan.xac_minh(uid, nd['email'], nd['email'])   # mở được thư nghĩa là đúng chủ email
            return vao_tai_khoan(tai_khoan.doi_mat_khau(uid, mat_khau))
    return trang_tai_khoan('dat_lai', 'Đặt lại mật khẩu', 'Lưu mật khẩu mới', loi)

@app.route('/api/tien-trinh', methods=['POST'])
def api_tien_trinh():
    nd, moi = nguoi_dung(), request.get_json()
    if not nd:
        return jsonify({'error': 'Unauthorized'}), 401
    if not isinstance(moi, dict):
        return jsonify({'error': 'Invalid input.'}), 400
    tai_khoan.luu_tien_trinh(nd, moi)
    return '', 204

# ==============================================================================
# LỊCH HỌC VÀ EMAIL NHẮC
# ==============================================================================
def gui_hoac_in(email, tieu_de, loi_dan, duong_dan, chan=None):
    """Gửi email có liên kết trong trang; chạy trên máy chưa cấu hình email thì in ra cửa sổ dòng lệnh."""
    goc, gui_duoc = cau_hinh_email()
    if gui_duoc:
        tai_khoan.gui_email(email, tieu_de, loi_dan, goc + duong_dan, chan and (chan[0], goc + chan[1]))
    else:
        print(f"Chưa cấu hình email. {tieu_de}: {loi_dan} {duong_dan}", flush=True)

def gui_xac_nhan_nhac(email, duong_dan, lang):
    try:
        gui_hoac_in(email, dich('Xác nhận nhận email nhắc lịch học', lang), dich(
            'Mở liên kết dưới đây và bấm nút để bật email nhắc lịch học. Nếu bạn không yêu cầu, hãy bỏ qua email này.', lang), duong_dan)
    except Exception:
        app.logger.exception('Không gửi được email xác nhận nhắc lịch')

def duong_dan_nhac(uid, bat, lang):
    return url_for('nhac_lich', ma=ky_nhac_lich.dumps([uid, bat]), lang=lang)

def gui_nhac(buoi):
    """Email nhắc một buổi học; chạy ở luồng nền nên phải tự dựng ngữ cảnh cho url_for."""
    lang = buoi['lang']
    thu, gio = lich_hoc.thu_gio(buoi)
    khoa = lich_hoc.bai_ke_tiep(json.loads(buoi['tien_trinh']), buoi['chuong'])
    luc = f"{dich(lich_hoc.THU[thu], lang)}, {gio}"
    with app.test_request_context():
        gui_hoac_in(buoi['email'], f"{dich('Nhắc lịch học', lang)}: {luc}",
                    f"{dich('Buổi học của bạn (giờ Việt Nam):', lang)} {luc}. {dich('Bài kế tiếp:', lang)} {dich(MUC[khoa][0], lang)}",
                    url_for(MUC[khoa][2], lang=lang, **MUC[khoa][3]),
                    (dich('Tắt nhắc qua email', lang), duong_dan_nhac(buoi['nguoi_dung'], 0, lang)))

def bao_loi_he_thong(chu):
    """Email cho người quản trị khi có lỗi mới; chi tiết nằm ở trang quản trị, không gửi qua email."""
    if QUAN_TRI and cau_hinh_email()[1]:
        tai_khoan.gui_email(QUAN_TRI, 'Trang học gặp lỗi mới', chu, cau_hinh_email()[0] + '/quan-tri')

def khoi_dong_nhac():
    if app.config['TAI_KHOAN']:
        logging.getLogger().addHandler(van_hanh.GhiLoi(bao_loi_he_thong))
    if app.config['TAI_KHOAN'] and (cau_hinh_email()[1] or not TREN_RENDER):
        lich_hoc.chay_nen(gui_nhac)
    if app.config['TAI_KHOAN'] and cau_hinh_email()[1]:         # không báo trước được thì không bao giờ xoá
        threading.Thread(target=don_tai_khoan, daemon=True, name='don-tai-khoan').start()

def gui_bao_xoa(nd, con):
    """Email báo tài khoản sắp bị xoá. Không biết chủ dùng ngôn ngữ nào nên viết cả hai."""
    tieu_de = f'Tài khoản của bạn sẽ bị xoá sau {con} ngày'
    loi_dan = ('Bạn đã lâu không đăng nhập trang học thuật toán bằng email này, nên tài khoản và tiến trình học sắp bị xoá. '
               'Muốn giữ lại, hãy mở liên kết dưới đây và bấm nút. Không cần nữa thì bỏ qua email này.')
    with app.test_request_context():
        duong_dan = url_for('giu_tai_khoan', ma=ky_giu.dumps(nd['id']))
    gui_hoac_in(nd['email'], f"{tieu_de} / {dich(tieu_de, 'en')}", f"{loi_dan} / {dich(loi_dan, 'en')}", duong_dan)

def don_tai_khoan():
    while True:
        try:
            if so := tai_khoan.don_bo_khong(gui_bao_xoa, time.time(), tai_khoan.thu_da_toi):
                app.logger.warning('Đã xoá %d tài khoản bỏ không', so)
        except Exception:
            app.logger.exception('Lỗi khi dọn tài khoản bỏ không')
        time.sleep(tai_khoan.NGAY)

@app.route('/giu-tai-khoan', methods=['GET', 'POST'])
def giu_tai_khoan():
    """Liên kết trong email báo xoá. Có chữ ký nên không cần đăng nhập; phải bấm nút vì máy quét thư tự mở mọi liên kết."""
    try:
        nd = tai_khoan.lay(ky_giu.loads(request.args.get('ma', ''), max_age=60 * tai_khoan.NGAY))
    except BadData:
        nd = None
    if not nd:
        return render_template('nhac_lich.html', tieu_de='Giữ tài khoản', hong=True, chu='Liên kết không hợp lệ hoặc tài khoản đã bị xoá.'), 400
    if request.method == 'POST':
        tai_khoan.ghi_hoat_dong({**dict(nd), 'lan_cuoi': 0})
        tai_khoan.xac_minh(nd['id'], nd['email'], nd['email'])
        return render_template('nhac_lich.html', tieu_de='Giữ tài khoản', email=nd['email'], chu='Đã giữ lại tài khoản:')
    return render_template('nhac_lich.html', tieu_de='Giữ tài khoản', email=nd['email'], chu='Giữ lại tài khoản và tiến trình học của:', nut='Giữ tài khoản')

@app.route('/tai-khoan', methods=['GET', 'POST'])
def tai_khoan_cua_toi():
    nd, loi, xong, viec = nguoi_dung(), None, None, request.form.get('viec')
    if not nd:
        return redirect(url_for('dang_nhap'))
    if request.method == 'POST':
        han_che(ip_khach(), 1)
        if viec == 'ten':
            loi = cong_dong.dat_ten(nd['id'], request.form.get('ten', ''))
            xong = 'Đã lưu tên hiển thị.'
        elif viec == 'xac_minh':
            loi = None if nd['da_xac_minh'] else gui_xac_minh(nd, nd['email'])
            xong = 'Đã gửi liên kết xác minh. Hãy xem cả mục thư rác.'
        elif not dung_la_chu(nd):
            loi = 'Mật khẩu không đúng.' if co_mat_khau(nd) else 'Email không khớp.'
        elif viec == 'email':
            moi = o_email()
            loi = tai_khoan.kiem_nhap(moi, 'x' * 8) or ('Email này đã có tài khoản. Hãy đăng nhập.' if tai_khoan.tim(moi) else gui_xac_minh(nd, moi))
            xong = 'Đã gửi liên kết tới email mới. Email chỉ đổi sau khi bạn bấm nút trong thư đó.'
        elif viec == 'xoa':
            tai_khoan.xoa(nd['id'])
            session.clear()
            g.nguoi_dung = None
            return render_template('tai_khoan_cua_toi.html', da_xoa=True)
        g.pop('nguoi_dung', None)
        nd = nguoi_dung()
    return render_template('tai_khoan_cua_toi.html', loi=loi, xong=not loi and xong, viec=viec, nd=nd, ngay=tai_khoan.NGAY_BO_KHONG, co_mat_khau=co_mat_khau(nd),
                           quan_tri=la_quan_tri(nd)), 400 if loi else 200

def co_mat_khau(nd):
    return not nd['mat_khau'].startswith(tai_khoan.KHONG_MAT_KHAU)

def dung_la_chu(nd):
    """Xác nhận trước việc quan trọng: mật khẩu, hoặc gõ lại email nếu tài khoản chỉ vào bằng Google."""
    if not co_mat_khau(nd):
        return request.form.get('mat_khau', '').strip().lower() == nd['email']
    han_che(('dang-nhap', ip_khach(), nd['email']), 6)
    return tai_khoan.dung_mat_khau(nd, request.form.get('mat_khau', '')[:129])

def la_quan_tri(nd):
    return bool(nd and QUAN_TRI and nd['email'] == QUAN_TRI and nd['da_xac_minh'])

@app.route('/quan-tri', methods=['GET', 'POST'])
def quan_tri():
    """Lỗi máy chủ, tin báo lỗi và sao lưu. Người khác thấy 404 như trang không có."""
    nd, loi = nguoi_dung(), None
    if not la_quan_tri(nd):
        abort(404)
    if request.method == 'POST':
        if dung_la_chu(nd):
            return Response(van_hanh.sao_luu(), mimetype='application/x-ndjson',
                            headers={'Content-Disposition': f'attachment; filename=sao-luu-{time.strftime("%Y-%m-%d")}.jsonl', 'Cache-Control': 'no-store'})
        loi = 'Mật khẩu không đúng.' if co_mat_khau(nd) else 'Email không khớp.'
    return render_template('quan_tri.html', loi=loi, co_mat_khau=co_mat_khau(nd), gio=gio_viet_nam,
                           dem={b: tai_khoan._chay(f'SELECT COUNT(*) AS so FROM {b}')['so'] for b in van_hanh.BANG},
                           loi_he_thong=tai_khoan.tat_ca('SELECT * FROM loi_he_thong ORDER BY lan_cuoi DESC LIMIT 50'),
                           bao_loi=tai_khoan.tat_ca('SELECT * FROM bao_loi ORDER BY id DESC LIMIT 100')), 400 if loi else 200

def gio_viet_nam(luc):
    return datetime.fromtimestamp(luc, lich_hoc.VN).strftime('%d/%m/%Y %H:%M')

# ==============================================================================
# CỘNG ĐỒNG: XẾP HẠNG CTF, HỎI ĐÁP
# ==============================================================================
@app.route('/ctf/xep-hang')
def bang_xep_hang():
    return render_template('xep_hang.html', hang=cong_dong.xep_hang(), so_ctf=len(CTF))

@app.route('/hoi-dap', methods=['GET', 'POST'])
def hoi_dap():
    bai, loi = request.values.get('bai', ''), None
    if bai and bai not in MUC:
        abort(404)
    if request.method == 'POST':
        ma, loi = dang_bai(bai=bai)
        if ma:
            return redirect(url_for('chu_de', ma=ma))
    ds = cong_dong.cau_hoi(bai, min(max(0, request.args.get('truoc', 0, type=int)), 2 ** 31 - 1))
    return render_template('hoi_dap.html', bai=bai, cau_hoi=ds, them=ds[-1]['id'] if len(ds) == cong_dong.MOI_TRANG else None,
                           loi=loi, noi_dung=request.form.get('noi_dung', '')[:3000], gio=gio_viet_nam), 400 if loi else 200

@app.route('/hoi-dap/<int:ma>', methods=['GET', 'POST'])
def chu_de(ma):
    if ma >= 2 ** 31:
        abort(404)
    loi = None
    if request.method == 'POST':
        moi, loi = dang_bai(cha=ma)
        if moi:
            return redirect(url_for('chu_de', ma=ma, _anchor='cuoi'))
    ds = cong_dong.chu_de(ma)
    if not ds:
        abort(404)
    return render_template('chu_de.html', ds=ds, ma=ma, loi=loi, noi_dung=request.form.get('noi_dung', '')[:3000], gio=gio_viet_nam,
                           quan_tri=la_quan_tri(nguoi_dung())), 400 if loi else 200

def dang_bai(**them):
    nd = nguoi_dung()
    if not nd:
        return None, 'Hãy đăng nhập để đăng bài.'
    han_che(ip_khach(), 2)
    return cong_dong.viet(nd, request.form.get('noi_dung', '').encode('utf-8', 'replace').decode(), **them)

@app.route('/hoi-dap/<int:ma>/xoa', methods=['POST'])
def xoa_bai_viet(ma):
    nd = nguoi_dung()
    bai = nd and ma < 2 ** 31 and cong_dong.xoa_bai(ma, None if la_quan_tri(nd) else nd['id'])
    if not bai:
        abort(404)
    return redirect(url_for('chu_de', ma=bai['cha']) if bai['cha'] else url_for('hoi_dap'))

@app.route('/lich-hoc', methods=['GET', 'POST'])
def trang_lich_hoc():
    nd, loi, ma_loi = nguoi_dung(), None, 400
    if not nd:
        return redirect(url_for('dang_nhap'))
    uid, gui_duoc = nd['id'], cau_hinh_email()[1] or not TREN_RENDER
    if request.method == 'POST':
        han_che(ip_khach(), 1)
        viec, xin = request.form.get('viec'), False
        if viec == 'them':
            xin = not lich_hoc.cua(uid)                 # buổi đầu tiên: gửi luôn email xác nhận
            loi = lich_hoc.them(uid, set(request.form.getlist('thu', type=int)), request.form.get('gio', ''),
                                request.form.get('truoc', type=int), request.form.get('chuong', ''), ngon_ngu())
        elif viec == 'xoa':
            lich_hoc.xoa(uid, request.form.get('ma', 0, type=int))
        elif viec == 'xac_nhan':
            xin = True
        if xin and not loi and gui_duoc and not lich_hoc.dang_bat(uid):
            if tai_khoan.con_luot_dat_lai('nhac:' + nd['email']):
                threading.Thread(target=gui_xac_nhan_nhac, args=(nd['email'], duong_dan_nhac(uid, 1, ngon_ngu()), ngon_ngu())).start()
            else:
                loi, ma_loi = 'Bạn đã xin email xác nhận quá 5 lần hôm nay. Hãy thử lại vào ngày mai.', 429
        if not loi:
            return redirect(url_for('trang_lich_hoc'))
    return render_template('lich_hoc.html', trang='lich_hoc', buoi=lich_hoc.cua(uid), dang_bat=lich_hoc.dang_bat(uid), gui_duoc=gui_duoc,
                           loi=loi, lien_ket_tat=duong_dan_nhac(uid, 0, ngon_ngu()), thu_gio=lich_hoc.thu_gio, ten_thu=lich_hoc.THU,
                           nhac_truoc=lich_hoc.NHAC_TRUOC, chuong=CHUONG_TAT), ma_loi if loi else 200

@app.route('/nhac-lich', methods=['GET', 'POST'])
def nhac_lich():
    """Nơi các liên kết bật, tắt trong email trỏ tới. Có chữ ký nên không cần đăng nhập."""
    try:
        uid, bat = ky_nhac_lich.loads(request.args.get('ma', ''))
        nd = tai_khoan.lay(uid)
    except BadData:
        nd = None
    if not nd:
        return render_template('nhac_lich.html', hong=True, chu='Liên kết không hợp lệ.'), 400
    if request.method == 'POST':
        lich_hoc.dat_nhac(uid, bat)
        tai_khoan.xac_minh(uid, nd['email'], nd['email'])
        return render_template('nhac_lich.html', email=nd['email'], chu='Đã bật email nhắc lịch học cho:' if bat else 'Đã tắt email nhắc lịch học cho:')
    return render_template('nhac_lich.html', email=nd['email'], chu='Bật email nhắc lịch học cho:' if bat else 'Tắt email nhắc lịch học cho:',
                           nut='Bật nhắc qua email' if bat else 'Tắt nhắc qua email')

def loi_khong_co_bai(khoa):
    return jsonify({"error": dich(f"Không có thuật toán '{khoa}'.", ngon_ngu())}), 404

def ngu_canh_danh_muc(khoa):
    """Biến mà _danh_muc.html cần để vẽ danh mục và đánh dấu mục đang chọn."""
    ma = MON_CUA_BAI[khoa]
    chuong = MON[ma][2]
    thu_tu = [k for _, dm in chuong for k in dm]
    i = thu_tu.index(khoa)
    return {"trang": ma, "ma_mon": ma, "chuong": chuong, "danh_muc": DANH_MUC, "khoa": khoa, "ten_chuong": next(ten for ten, dm in chuong if khoa in dm),
            "so_bai": i + 1, "tong_bai": len(thu_tu), "bai_truoc": thu_tu[i - 1] if i else None, "bai_sau": thu_tu[i + 1] if i + 1 < len(thu_tu) else None}

@app.route('/<any("it", "an-ninh-mang", "electrical-engineering"):ma>')
def trang_mon(ma):
    return render_template('mon.html', trang=ma, ma=ma, lo_trinh=LO_TRINH, so_bai_tap=len(BAI_TAP), so_ctf=len(CTF),
                           bai_tap_ic=mach_ic.BAI_TAP_IC, bai_theo_bai=mach_ic.BAI_TAP_THEO_BAI, chuong_ic=mach_ic.CHUONG_IC, muc=MUC_KHO)

@app.route('/', methods=['GET'])
def index():
    if 'n' in request.args:  # liên kết cũ /?n=..&k=.. từ khi trang chủ là trang chỉnh hợp
        return redirect(url_for('chinh_hop') + '?' + urlencode(list(request.args.items())))   # không đưa tham số lạ vào url_for
    khoa_mau = random.choice(list(DANH_MUC))
    return render_template('index.html', danh_muc=DANH_MUC, khoa_mau=khoa_mau, bai_mau=BAI_GIANG[khoa_mau], so_bai_tap=len(BAI_TAP), so_ctf=len(CTF), lo_trinh=LO_TRINH)

@app.route('/chinh-hop', methods=['GET', 'POST'])
def chinh_hop():
    ket_qua_de_quy = []
    trace_data = []
    trace_truncated = False
    n, k, so_luong = 0, 0, 0
    error = None
    da_chay = False
    so_sanh = None
    
    page = request.args.get('page', 1, type=int)
    per_page = 50

    n_str = request.form.get('n') if request.method == 'POST' else request.args.get('n')
    k_str = request.form.get('k') if request.method == 'POST' else request.args.get('k')
    
    che_do = request.form.get('che_do') if request.method == 'POST' else request.args.get('che_do', 'hoc')
    co_rang_buoc = (request.form.get('co_rang_buoc') == 'on') if request.method == 'POST' else (request.args.get('co_rang_buoc') == '1')

    if n_str is not None and k_str is not None:
        try:
            n = int(n_str)
            k = int(k_str)
            da_chay = True
            
            if request.method == 'POST':
                page = 1

            # Tư duy: Giới hạn n động để bảo vệ RAM server khỏi bị OOM (Out Of Memory)
            if co_rang_buoc:
                max_n = 8
            elif che_do == 'dem':
                max_n = 12
            elif che_do == 'hoc':
                max_n = 11
            else:
                max_n = 10

            # Validate tham số đầu vào
            if n < 0:
                error = "Vui lòng nhập n là số nguyên không âm."
            elif n > max_n:
                error = f"Chế độ hiện tại chỉ hỗ trợ n trong khoảng 0 đến {max_n}."
            elif k < 0 or k > n:
                error = "Vui lòng nhập k thoả mãn 0 <= k <= n."
            else:
                so_luong = so_chinh_hop(n, k)

                if co_rang_buoc:
                    full_de_quy, so_sanh = tinh_co_luu(tinh_toan.chinh_hop_rang_buoc, n, k)
                    trace_data = []
                    
                    # Chuyển đổi index sang ký tự (A, B, C...) để dễ nhìn
                    chars = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']
                    full_de_quy = [[chars[v-1] for v in day] for day in full_de_quy]

                    total_pages = max(1, (len(full_de_quy) + per_page - 1) // per_page)
                    page = min(max(page, 1), total_pages)
                    start_idx = (page - 1) * per_page
                    end_idx = start_idx + per_page
                    ket_qua_de_quy = full_de_quy[start_idx:end_idx]

                elif che_do == 'hoc':
                    # Tư duy: Chỉ mô phỏng tối đa 1000 bước để tránh treo trình duyệt
                    _, trace_data = liet_ke_chinh_hop_co_trace(n, k, max_steps=1000)
                    ket_qua_de_quy = []
                    total_pages = 1
                    if len(trace_data) >= 1000:
                        trace_truncated = True

                elif che_do == 'dem':
                    ket_qua_de_quy = []
                    total_pages = 1

                else:  # che_do == 'liet_ke'
                    total_pages = max(1, (so_luong + per_page - 1) // per_page)
                    page = min(max(page, 1), total_pages)
                    # TƯ DUY: Sử dụng hàm đã được bọc Cache thay vì gọi trực tiếp logic
                    ket_qua_de_quy = get_cached_page_data(n, k, page, per_page)

                if request.method == 'POST':
                    luu_lich_su(n, k, so_luong, co_rang_buoc, che_do if che_do in ('hoc', 'dem') else 'liet_ke')
                    
        except ValueError:
            error = "Dữ liệu nhập vào không hợp lệ."
            
    if 'total_pages' not in locals():
        total_pages = 1

    page_range = get_pagination_range(page, total_pages)

    # Lấy lịch sử gần đây
    db = get_db()
    try:
        lich_su = db.execute('SELECT * FROM history ORDER BY id DESC LIMIT 5').fetchall()
    except sqlite3.OperationalError:
        lich_su = []

    return render_template('chinh_hop.html', **ngu_canh_danh_muc('chinh_hop'),
                           n=n, k=k, so_luong=so_luong, 
                           ket_qua_de_quy=ket_qua_de_quy,
                           trace_data=trace_data,
                           trace_truncated=trace_truncated,
                           lich_su=lich_su,
                           error=error, da_chay=da_chay,
                           page=page, total_pages=total_pages,
                           page_range=page_range,
                           co_rang_buoc=co_rang_buoc, so_sanh=so_sanh,
                           che_do=che_do)

# ==============================================================================
# RESTFUL API (TÍCH HỢP REDIS CACHE)
# ==============================================================================
# TƯ DUY: tinh_co_luu() lưu kết quả theo (hàm, đối số) và chạy phần tính trong tiến trình con.

@app.route('/api/permutations', methods=['GET'])
def api_permutations():
    try:
        n = int(request.args.get('n', 0))
        k = int(request.args.get('k', 0))
        
        if n < 0 or n > 8 or k < 0 or k > n:
            return jsonify({"error": "Invalid input. Require 0 <= k <= n <= 8."}), 400
            
        so_luong = so_chinh_hop(n, k)
        ket_qua = tinh_co_luu(liet_ke_chinh_hop, n, k)
        
        return jsonify({
            "status": "success",
            "n": n,
            "k": k,
            "count": so_luong,
            "data": ket_qua
        })
    except ValueError:
        return jsonify({"error": "Invalid parameter type."}), 400

@app.route('/api/verify', methods=['GET'])
def api_verify():
    try:
        n = int(request.args.get('n', 0))
        k = int(request.args.get('k', 0))
        
        if n < 0 or n > 8 or k < 0 or k > n:
            return jsonify({"error": "Tính năng kiểm tra tự động chỉ hỗ trợ n <= 8 để đảm bảo không bị Timeout."}), 400
            
        results = tinh_co_luu(kiem_tra_tinh_dung, n, k)
        all_passed = all(r["status"] for r in results)
        
        return jsonify({
            "all_passed": all_passed,
            "results": results
        })
    except ValueError:
        return jsonify({"error": "Invalid parameter type."}), 400

# ==============================================================================
# XUẤT CSV BẰNG STREAM (STREAMING RESPONSE)
# ==============================================================================
# TƯ DUY: Không thể cache API này vì file có thể lên tới hàng triệu dòng.
# Sử dụng Generator (yield) để gửi từng dòng CSV về client, giảm RAM tối đa.

_luot_xuat = threading.BoundedSemaphore(3)          # mỗi lượt tải giữ một luồng cho tới khi xong

@app.route('/api/export', methods=['GET'])
def api_export():
    try:
        n = int(request.args.get('n', 0))
        k = int(request.args.get('k', 0))
        co_rang_buoc = request.args.get('co_rang_buoc') == '1'
        
        if n < 0 or k < 0 or k > n:
            return jsonify({"error": "Tham số không hợp lệ. Yêu cầu 0 <= k <= n."}), 400
            
        if co_rang_buoc and n > 8:
            return jsonify({"error": "Chế độ ràng buộc chỉ hỗ trợ n <= 8."}), 400
        if not co_rang_buoc and n > 12:
            return jsonify({"error": "Tham số không hợp lệ. Chế độ thường yêu cầu n <= 12."}), 400
            
        MAX_ROWS = 2000000
        
        if co_rang_buoc:
            full_res, _ = tinh_co_luu(tinh_toan.chinh_hop_rang_buoc, n, k)
            so_luong = len(full_res)
            chars = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']
            data_source = ([chars[v-1] for v in day] for day in full_res)
        else:
            so_luong = so_chinh_hop(n, k)
            data_source = sinh_ke_tiep_chinh_hop_generator(n, k)

        if so_luong > MAX_ROWS:
            return jsonify({
                "error": f"File quá lớn ({so_luong} dòng). Để đảm bảo an toàn cho Server, hệ thống chỉ cho phép tải tối đa {MAX_ROWS} dòng. Vui lòng giảm n hoặc k."
            }), 400
            
        def generate_csv():
            data = io.StringIO()
            writer = csv.writer(data)
            
            writer.writerow(['STT', 'Chỉnh hợp'])
            yield '\ufeff' + data.getvalue() # Thêm BOM UTF-8 cho Excel
            data.seek(0)
            data.truncate(0)
            
            count = 1
            for day in data_source:
                day_str = "[" + ", ".join(map(str, day)) + "]"
                writer.writerow([count, day_str])
                yield data.getvalue()
                
                data.seek(0)
                data.truncate(0)
                count += 1
                
        if not _luot_xuat.acquire(blocking=False):
            raise tinh_toan.QuaTai(503)
        tra_loi = Response(
            generate_csv(), 
            mimetype='text/csv', 
            headers={'Content-Disposition': f'attachment; filename=chinh_hop_n{n}_k{k}.csv'}
        )
        tra_loi.call_on_close(_luot_xuat.release)
        return tra_loi
        
    except ValueError:
        return jsonify({"error": "Invalid parameter type."}), 400

# ==============================================================================
# CÁC THUẬT TOÁN BỔ SUNG (Chương 3 giáo trình + Algorithms Notes)
# ==============================================================================
@app.route('/thuat-toan', methods=['GET'])
def thuat_toan_khac():
    khoa = request.args.get('algo')
    if khoa not in DANH_MUC:
        khoa = next(iter(DANH_MUC))
    lang = ngon_ngu()
    ket_qua, error = None, None
    if request.args.get('chay') == '1':
        try:
            ket_qua = tinh_co_luu(tinh_toan.chay_bai, khoa, tham_so(khoa), lang)
        except ValueError as e:
            error = dich(str(e), lang)
    return render_template("thuat_toan.html", **ngu_canh_danh_muc(khoa),
                           bai_giang=BAI_GIANG[khoa], ma_gia=MA_GIA[khoa], ma=dich_ma(ma_nguon(DANH_MUC[khoa][4]), lang),
                           ma_khac=ma_khac(khoa), ghi_san=list(buoc_ghi_san(khoa)), bai_tap=BAI_TAP, bai_tap_cua_bai=BAI_THEO_BAI_HOC.get(khoa, []),
                           ctf={k: c for k, c in CTF.items() if c['bai'] == khoa}, muc=MUC_KHO, can_hoc=CAN_HOC.get(khoa, []),
                           ham=[o.__name__ for o in cac_ham(DANH_MUC[khoa][4])],
                           url_trace=url_for('api_trace', khoa=khoa, **{'lang': lang} if lang != 'vi' else {}) + ''.join('&' + urlencode([c]) for c in tham_so(khoa)),
                           params=request.args, ket_qua=ket_qua, error=error)

@app.route('/api/algorithms', methods=['GET'])
def api_algorithms():
    lang = ngon_ngu()
    return jsonify([
        {"key": k, "name": dich(v[0], lang), "group": dich(v[1], lang), "source": dich(v[2], lang),
         "params": [{"name": t, "label": dich(l, lang), "default": d} for t, l, d in v[3]]}
        for k, v in DANH_MUC.items()
    ])

@app.route('/api/algorithms/<khoa>', methods=['GET'])
def api_run_algorithm(khoa):
    if khoa not in DANH_MUC:
        return loi_khong_co_bai(khoa)
    try:
        return jsonify({"status": "success", "algorithm": khoa, **tinh_co_luu(tinh_toan.chay_bai, khoa, tham_so(khoa), ngon_ngu())})
    except ValueError as e:
        return jsonify({"error": dich(str(e), ngon_ngu())}), 400

@app.route('/api/algorithms/<khoa>/verify', methods=['GET'])
def api_verify_algorithm(khoa):
    """Đối chiếu thuật toán với cách tính độc lập trên dữ liệu ngẫu nhiên mới (không cache)."""
    if khoa not in DANH_MUC:
        return loi_khong_co_bai(khoa)
    return jsonify(tinh(tinh_toan.kiem_tra_bai, khoa, request.args.get('seed', type=int), ngon_ngu()))

@app.route('/api/algorithms/<khoa>/quiz', methods=['GET'])
def api_quiz(khoa):
    """Một câu hỏi trắc nghiệm ngẫu nhiên của bài (không cache)."""
    if khoa not in DANH_MUC:
        return loi_khong_co_bai(khoa)
    return jsonify(tao_cau_hoi(khoa, request.args.get('seed', type=int), ngon_ngu()))

@app.route('/api/algorithms/<khoa>/trace', methods=['GET'])
def api_trace(khoa):
    """Các bước chạy từng dòng mã Python; ?ham= để chỉ ghi từ khi hàm đó được gọi.
    ?nn=c|cpp|rs: bước đã ghi sẵn của chương trình C, C++, Rust với dữ liệu viết trong mã (cong_cu/ghi_buoc.py)."""
    if khoa not in DANH_MUC:
        return loi_khong_co_bai(khoa)
    nn = request.args.get('nn')
    if nn and nn not in buoc_ghi_san(khoa):
        return jsonify({"error": dich('Bài này không có mô phỏng ở ngôn ngữ đó.', ngon_ngu())}), 404
    try:
        nen = (buoc_ghi_san(khoa)[nn].read_bytes() if nn else
               tinh_co_luu(tinh_toan.mo_phong_nen, khoa, tham_so(khoa), request.args.get('ham') or None, ngon_ngu()))
        tra_loi = Response(mimetype='application/json')
        if 'v' in request.args:
            tra_loi.cache_control.public, tra_loi.cache_control.max_age = True, LUU_KET_QUA
        tra_loi.vary.add('Accept-Encoding')
        if 'gzip' in request.accept_encodings:
            tra_loi.data, tra_loi.content_encoding = nen, 'gzip'
        else:
            tra_loi.data = gzip.decompress(nen)
        return tra_loi
    except ValueError as e:
        return jsonify({"error": dich(str(e), ngon_ngu())}), 400

# ==============================================================================
# BÀI TẬP TỰ CHẤM
# ==============================================================================
MUC_KHO = {1: 'Dễ', 2: 'Trung bình', 3: 'Khó'}

@app.route('/bai-tap')
def danh_sach_bai_tap():
    return render_template('bai_tap.html', bai_tap=BAI_TAP, bai_theo_nhom=BAI_THEO_NHOM, muc=MUC_KHO,
                           theo_chuong=[(ten, ds) for ten, dm in CHUONG_TAT if (ds := [k for b in dm for k in BAI_THEO_BAI_HOC.get(b, ())])])

@app.route('/bai-tap/<khoa>')
def trang_bai_tap(khoa):
    if khoa not in BAI_TAP:
        abort(404)
    thu_tu = list(BAI_TAP)
    i, bai = thu_tu.index(khoa), BAI_TAP[khoa]
    return render_template('bai_tap_chi_tiet.html', khoa=khoa, bai=bai, bai_tap=BAI_TAP,
                           ten_nhom=next((ten for ten, ds in BAI_THEO_NHOM if khoa in ds), None), muc=MUC_KHO, danh_muc=DANH_MUC,
                           loi_giai=dich_ma(bai['loi_giai'], ngon_ngu()),
                           bai_truoc=thu_tu[i - 1] if i else None, bai_sau=thu_tu[i + 1] if i + 1 < len(thu_tu) else None)

# ==============================================================================
# LỘ TRÌNH HỌC, BÁO LỖI, RIÊNG TƯ, TỆP CHO MÁY TÌM KIẾM
# ==============================================================================
def muc_hoc(khoa):
    """(tên, loại, địa chỉ) của một mục học được."""
    ten, loai, trang, tham = MUC[khoa]
    return ten, loai, url_for(trang, **tham)

@app.route('/lo-trinh')
def danh_sach_lo_trinh():
    lang = ngon_ngu()
    return render_template('lo_trinh.html', lo_trinh=LO_TRINH, bai={k: (dich(MUC[k][0], lang), muc_hoc(k)[2]) for k in MON_CUA_BAI})

@app.route('/lo-trinh/<ma>')
def trang_lo_trinh(ma):
    if ma not in LO_TRINH:
        abort(404)
    return render_template('lo_trinh_chi_tiet.html', ma=ma, di=LO_TRINH[ma])

@app.route('/bao-loi', methods=['GET', 'POST'])
def bao_loi():
    trang = request.values.get('trang', '')[:300]
    if not re.fullmatch(r'/(?![/\\])[^\s]*', trang):          # chỉ nhận đường dẫn trong trang này
        trang = '/'
    noi_dung, lien_he = (request.form.get(o, '').strip() for o in ('noi_dung', 'lien_he'))
    loi = xong = None
    if request.method == 'POST':
        han_che(ip_khach(), 3)
        if not 10 <= len(noi_dung) <= 2000 or len(lien_he) > 254:
            loi = 'Hãy mô tả lỗi bằng 10 đến 2000 ký tự.'
        elif not tai_khoan.con_luot_dat_lai('bao-loi:' + mang_khach(), 10):
            loi = 'Bạn đã gửi 10 tin hôm nay. Hãy thử lại vào ngày mai.'
        else:
            tai_khoan.them_bao_loi(trang, noi_dung, lien_he)
            if cau_hinh_email()[1] and tai_khoan.con_luot_dat_lai('bao-loi', 30):    # chủ trang nhận nhiều nhất 30 email mỗi ngày
                threading.Thread(target=gui_bao_loi, args=(trang, noi_dung, lien_he)).start()
            xong = True
    return render_template('bao_loi.html', trang_loi=trang, noi_dung=noi_dung, lien_he=lien_he, loi=loi, xong=xong), 400 if loi else 200

def gui_bao_loi(trang, noi_dung, lien_he):
    try:
        gui_hoac_in(tai_khoan.EMAIL_GUI, 'Báo lỗi trên trang học', f"{noi_dung} (liên hệ: {lien_he or 'không để lại'})", trang)
    except Exception:
        app.logger.exception('Không gửi được email báo lỗi')

@app.route('/rieng-tu')
def rieng_tu():
    return render_template('rieng_tu.html', ngay=tai_khoan.NGAY_BO_KHONG)

def dia_chi_goc():
    return cau_hinh_email()[0] or request.host_url.rstrip('/')

@app.context_processor
def ngu_canh_dia_chi():
    """Địa chỉ chuẩn của trang cho máy tìm kiếm: bỏ mọi tham số trừ bài đang mở."""
    def dia_chi(lang):
        q = {k: request.args[k] for k in ('algo',) if k in request.args} | ({'lang': 'en'} if lang == 'en' else {})
        return dia_chi_goc() + request.path + ('?' + urlencode(q) if q else '')
    return {'dia_chi': dia_chi, 'dia_chi_goc': dia_chi_goc}

@app.route('/robots.txt')
def robots():
    cam = ''.join(f'Disallow: {url_for(e)}\n' for e in ('trang_lich_hoc', 'nhac_lich', 'tai_khoan_cua_toi', 'giu_tai_khoan', 'quen_mat_khau', 'dat_lai_mat_khau', 'xac_minh', 'vao_google', 'bao_loi'))
    return Response(f'User-agent: *\nDisallow: /api/\n{cam}Sitemap: {dia_chi_goc()}/sitemap.xml\n', mimetype='text/plain')

@app.route('/sitemap.xml')
def sitemap():
    trang = [url_for(e) for e in ('index', 'danh_sach_lo_trinh', 'danh_sach_bai_tap', 'danh_sach_ctf', 'danh_sach_tieng_anh', 'cai_dat', 'tai_lieu', 'chinh_hop', 'rieng_tu')]
    trang += [url_for('trang_mon', ma=m) for m in MON] + [url_for('trang_lo_trinh', ma=m) for m in LO_TRINH] + [muc_hoc(k)[2] for k in MUC]
    dong = ''.join(f'<url><loc>{escape(dia_chi_goc() + t)}</loc></url>\n' for t in trang)
    return Response(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{dong}</urlset>\n', mimetype='application/xml')

# ==============================================================================
# THỬ THÁCH CTF: dữ liệu và cờ riêng cho từng người, máy chủ không lưu gì
# ==============================================================================
def hat_ctf():
    """Hạt sinh dữ liệu của người này. Trộn SECRET_KEY vì mã nguồn công khai: không có nó thì ai cũng tự tính được cờ."""
    ai = app.config['TAI_KHOAN'] and nguoi_dung() and nguoi_dung()['id'] or session.setdefault('ctf', secrets.token_hex(8))
    return hmac.new(app.secret_key.encode(), f'ctf:{ai}'.encode(), hashlib.sha256).hexdigest()

@app.route('/ctf')
def danh_sach_ctf():
    return render_template('ctf.html', ctf=CTF, nhom=NHOM_CTF, muc=MUC_KHO, bai_tap=BAI_TAP, bai_va=[k for k in BAI_TAP if k.startswith('va_')])

@app.route('/ctf/<khoa>')
def trang_ctf(khoa):
    if khoa not in CTF:
        abort(404)
    thu_tu, bai = list(CTF), CTF[khoa]
    i = thu_tu.index(khoa)
    tra_loi = app.make_response(render_template(
        'ctf_chi_tiet.html', khoa=khoa, bai=bai, tep=ctf.du_lieu(khoa, hat_ctf())['tep'], nhom=NHOM_CTF, muc=MUC_KHO, ctf=CTF, bai_tap=BAI_TAP, danh_muc=DANH_MUC,
        bai_truoc=thu_tu[i - 1] if i else None, bai_sau=thu_tu[i + 1] if i + 1 < len(thu_tu) else None))
    tra_loi.headers['Cache-Control'] = 'no-store'
    return tra_loi

@app.route('/api/ctf/<khoa>/<any(co, thu):viec>', methods=['POST'])
def api_ctf(khoa, viec):
    """co: nộp cờ; thu: gửi một chuỗi vào ứng dụng giả lập của bài."""
    if khoa not in CTF or viec == 'thu' and not CTF[khoa]['thu']:
        return loi_khong_co_bai(khoa)
    gui = request.get_json()
    nhap = gui.get('nhap') if isinstance(gui, dict) else None
    if not isinstance(nhap, str):
        return jsonify({'error': 'Invalid input.'}), 400
    nhap = nhap.encode('utf-8', 'replace').decode()     # JSON cho phép nửa cặp surrogate, thứ không mã hoá lại được
    if viec == 'thu':
        return jsonify({'ra': tinh(ctf.thu, khoa, hat_ctf(), nhap)})
    dung = ctf.dung_co(khoa, hat_ctf(), nhap)
    if dung and app.config['TAI_KHOAN'] and nguoi_dung():
        cong_dong.ghi_co(nguoi_dung()['id'], khoa)
    return jsonify({'dung': dung, **({'giai': dich(CTF[khoa]['giai'], ngon_ngu())} if dung else {})})

# ==============================================================================
# VI MẠCH: bài học có mạch chạy được, bài tập tính toán
# ==============================================================================
@app.template_filter('chi_so')
def chi_so(s):
    return mach_ic.chi_so(s)

@app.route('/electrical-engineering/<khoa>')
def bai_ic(khoa):
    if khoa not in mach_ic.BAI_IC:
        abort(404)
    return render_template('mach_ic.html', bai=mach_ic.BAI_IC[khoa], bai_tap_ic=mach_ic.BAI_TAP_IC, bai_tap_cua_bai=mach_ic.BAI_TAP_THEO_BAI.get(khoa, []), muc=MUC_KHO, **ngu_canh_danh_muc(khoa))

@app.route('/electrical-engineering/bai-tap/<khoa>')
def bai_tap_ic(khoa):
    if khoa not in mach_ic.BAI_TAP_IC:
        abort(404)
    hat = request.args.get('hat', type=int)
    if hat is None or not 0 <= hat < 10 ** 6:
        hat = random.randrange(10 ** 6)
    thu_tu = list(mach_ic.BAI_TAP_IC)
    i = thu_tu.index(khoa)
    return render_template('mach_ic_bai_tap.html', trang='electrical-engineering', khoa=khoa, hat=hat, bai=mach_ic.BAI_TAP_IC[khoa], de=mach_ic.de_bai(khoa, hat, ngon_ngu()), hoc=mach_ic.BAI_IC, muc=MUC_KHO,
                           bai_truoc=thu_tu[i - 1] if i else None, bai_sau=thu_tu[i + 1] if i + 1 < len(thu_tu) else None)

@app.route('/api/electrical-engineering/<khoa>', methods=['POST'])
def api_bai_tap_ic(khoa):
    """dap: các câu trả lời; không có dap thì trả lời giải. Đề sinh lại từ hat nên máy chủ không lưu gì."""
    if khoa not in mach_ic.BAI_TAP_IC:
        return loi_khong_co_bai(khoa)
    gui = request.get_json()
    hat, dap = (gui.get('hat'), gui.get('dap')) if isinstance(gui, dict) else (None, None)
    if type(hat) is not int or not 0 <= hat < 10 ** 6 or dap is not None and not (isinstance(dap, list) and all(isinstance(d, str) for d in dap)):
        return jsonify({'error': 'Invalid input.'}), 400
    return jsonify(mach_ic.cham(khoa, hat, dap, ngon_ngu()))

# ==============================================================================
# TIẾNG ANH CHO KĨ SƯ
# ==============================================================================
@app.route('/tieng-anh')
def danh_sach_tieng_anh():
    return render_template('tieng_anh.html', trang='tieng_anh', bai=TIENG_ANH, khoa_ta={k: m for m, k in KHOA_TIENG_ANH.items()})

@app.route('/tieng-anh/<khoa>')
def bai_tieng_anh(khoa):
    if khoa not in TIENG_ANH:
        abort(404)
    thu_tu = list(TIENG_ANH)
    i = thu_tu.index(khoa)
    return render_template('tieng_anh_bai.html', trang='tieng_anh', khoa=next(m for m, k in KHOA_TIENG_ANH.items() if k == khoa), bai=TIENG_ANH[khoa], so_bai=i + 1, cac_bai=TIENG_ANH,
                           tu=[(t, nghia if ngon_ngu() == 'vi' else '', dn, vd) for t, nghia, dn, vd in TIENG_ANH[khoa]['tu']],
                           bai_truoc=thu_tu[i - 1] if i else None, bai_sau=thu_tu[i + 1] if i + 1 < len(thu_tu) else None)

# ==============================================================================
# TRA CỨU: CÀI ĐẶT MÔI TRƯỜNG, TÀI LIỆU THAM KHẢO
# ==============================================================================
@app.route('/cai-dat')
def cai_dat():
    he, may = request.args.get('he'), request.user_agent.string
    if he not in huong_dan.HE:
        he = 'macos' if 'Macintosh' in may else 'linux' if 'Linux' in may and 'Android' not in may else 'windows'
    return render_template('cai_dat.html', he=he, cac_he=huong_dan.HE, muc=huong_dan.MUC, can_cai=huong_dan.CAN_CAI,
                           ten_muc={m[0]: m[1] for m in huong_dan.MUC})

@app.route('/tai-lieu')
def tai_lieu():
    return render_template('tai_lieu.html', sach=huong_dan.SACH, doc_tai=huong_dan.DOC_TAI, trang_chinh_thuc=huong_dan.TRANG_CHINH_THUC,
                           bai_theo_sach={vt: [k for _, dm in CHUONG_TAT for k, v in dm.items() if vt in re.findall(r'\w+', v[2])]
                                          for nhom in huong_dan.SACH.values() for vt in nhom})

@app.route('/api/exercises/<khoa>/tests')
def api_bo_test(khoa):
    """Bộ test ngẫu nhiên kèm output đúng (không cache). Mã của người học không bao giờ được gửi lên đây."""
    if khoa not in BAI_TAP:
        return loi_khong_co_bai(khoa)
    return jsonify(tinh(bo_test, khoa, request.args.get('seed', type=int)))

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    khoi_dong_nhac()
    app.run(host='0.0.0.0', port=port, debug=False)
