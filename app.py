from flask import Flask, render_template, request, jsonify, g, Response, redirect, url_for
import gzip
import hashlib
import secrets
import sqlite3
import threading
import csv
import io
import os
from urllib.parse import urlencode

# NÂNG CẤP: Thư viện Cache phân tán và Quản lý biến môi trường
from flask_caching import Cache
from dotenv import load_dotenv

# Tự động nạp các biến từ file .env (chứa link Redis Upstash)
load_dotenv()

import tinh_toan
from logic import (so_chinh_hop, liet_ke_chinh_hop, 
                   liet_ke_chinh_hop_co_trace,
                   kiem_tra_tinh_dung, sinh_ke_tiep_chinh_hop_generator,
                   lay_phan_tu_cua_trang)
from thuat_toan import CHUONG, DANH_MUC
from thuat_toan.bai_giang import BAI_GIANG, cac_ham, ma_khac, ma_nguon
from thuat_toan.cau_hoi import tao_cau_hoi
from thuat_toan.dich import dich, dich_ma
from thuat_toan.ma_gia import MA_GIA

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 64 * 1024        # không trang nào cần gửi lên nhiều hơn
app.config['CACHE_THRESHOLD'] = 300                # số mục tối đa của SimpleCache, để RAM không phình theo số địa chỉ lạ
DATABASE = os.environ.get('DATABASE', 'history.db')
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
IP_HEADER = os.environ.get('IP_HEADER') or ('CF-Connecting-IP' if 'RENDER' in os.environ else None)

def ip_khach():
    return (IP_HEADER and request.headers.get(IP_HEADER)) or request.remote_addr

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
    """Chỉ lấy các tham số bài này khai báo, để địa chỉ thêm tham số rác vẫn trúng bộ nhớ đệm."""
    return tuple((ten, request.args[ten]) for ten, _, _ in DANH_MUC[khoa][3] if ten in request.args)

@app.before_request
def chan_gui_don_dap():
    g.nonce = secrets.token_urlsafe(16)
    if tinh_toan.BAT and request.endpoint != 'static':
        tinh_toan.tru(ip_khach(), tinh_toan.GIA_YEU_CAU)

@app.after_request
def tieu_de_bao_mat(tra_loi):
    tra_loi.headers['Content-Security-Policy'] = (
        f"default-src 'self'; script-src 'self' 'nonce-{g.get('nonce', '')}'; style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'")
    tra_loi.headers['X-Content-Type-Options'] = 'nosniff'
    tra_loi.headers['Referrer-Policy'] = 'same-origin'
    return tra_loi

@app.errorhandler(tinh_toan.QuaTai)
def qua_tai(e):
    chu = dich({429: 'Bạn gửi quá nhiều yêu cầu. Hãy chờ vài giây rồi thử lại.',
                503: 'Máy chủ đang bận. Hãy thử lại sau vài giây.'}[e.ma], ngon_ngu())
    tra_loi = jsonify({'error': chu}) if request.path.startswith('/api/') else Response(chu, mimetype='text/plain')
    return tra_loi, e.ma, {'Retry-After': '5'}

@app.url_defaults
def phien_ban_tep_tinh(endpoint, gia_tri):
    """Thêm ?v=<lần sửa cuối> vào tệp tĩnh để trình duyệt giữ được một năm mà vẫn nhận bản mới."""
    if endpoint == 'static' and 'v' not in gia_tri:
        try:
            gia_tri['v'] = int(os.stat(os.path.join(app.static_folder, gia_tri['filename'])).st_mtime)
        except OSError:
            pass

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
    return {'lang': lang, 't': lambda s: dich(s, lang), 'doi_ngon_ngu': lambda: f"{request.path}?{doi}"}

def loi_khong_co_bai(khoa):
    return jsonify({"error": dich(f"Không có thuật toán '{khoa}'.", ngon_ngu())}), 404

def ngu_canh_danh_muc(khoa):
    """Biến mà _danh_muc.html cần để vẽ danh mục và đánh dấu mục đang chọn."""
    return {"chuong": CHUONG, "danh_muc": DANH_MUC, "khoa": khoa,
            "ten_chuong": next(ten for ten, dm in CHUONG if khoa in dm)}

@app.route('/', methods=['GET'])
def index():
    if 'n' in request.args:  # liên kết cũ /?n=..&k=.. từ khi trang chủ là trang chỉnh hợp
        return redirect(url_for('chinh_hop') + '?' + urlencode(list(request.args.items())))   # không đưa tham số lạ vào url_for
    return render_template('index.html', chuong=CHUONG, danh_muc=DANH_MUC,
                           bai_mau=BAI_GIANG['noi_bot'])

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
    thu_tu = list(DANH_MUC)
    khoa = request.args.get('algo')
    if khoa not in DANH_MUC:
        khoa = thu_tu[0]
    vi_tri, lang = thu_tu.index(khoa), ngon_ngu()
    ket_qua, error = None, None
    if request.args.get('chay') == '1':
        try:
            ket_qua = tinh_co_luu(tinh_toan.chay_bai, khoa, tham_so(khoa), lang)
        except ValueError as e:
            error = dich(str(e), lang)
    return render_template("thuat_toan.html", **ngu_canh_danh_muc(khoa),
                           bai_giang=BAI_GIANG[khoa], ma_gia=MA_GIA[khoa], ma=dich_ma(ma_nguon(DANH_MUC[khoa][4]), lang),
                           ma_khac=ma_khac(khoa),
                           ham=[o.__name__ for o in cac_ham(DANH_MUC[khoa][4])], so_bai=vi_tri + 1,
                           bai_truoc=thu_tu[vi_tri - 1] if vi_tri else None,
                           bai_sau=thu_tu[vi_tri + 1] if vi_tri + 1 < len(thu_tu) else None,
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
    """Các bước chạy từng dòng mã Python; ?ham= để chỉ ghi từ khi hàm đó được gọi."""
    if khoa not in DANH_MUC:
        return loi_khong_co_bai(khoa)
    try:
        nen = tinh_co_luu(tinh_toan.mo_phong_nen, khoa, tham_so(khoa), request.args.get('ham') or None, ngon_ngu())
        tra_loi = Response(mimetype='application/json')
        tra_loi.vary.add('Accept-Encoding')
        if 'gzip' in request.accept_encodings:
            tra_loi.data, tra_loi.content_encoding = nen, 'gzip'
        else:
            tra_loi.data = gzip.decompress(nen)
        return tra_loi
    except ValueError as e:
        return jsonify({"error": dich(str(e), ngon_ngu())}), 400

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
