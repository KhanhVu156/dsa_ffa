"""gunicorn tự đọc tệp này khi chạy `gunicorn app:app` ở thư mục gốc."""

# Một tiến trình web nhiều luồng: bộ nhớ đệm và thùng giới hạn theo IP dùng chung được.
# Tính toán nặng nằm ở các tiến trình con của tinh_toan.py nên các luồng này luôn rảnh để trả trang.
workers = 1
worker_class = "gthread"
threads = 64
timeout = 60
limit_request_line = 8190
control_socket_disable = True            # không dùng cổng điều khiển gunicornc


def post_worker_init(worker):
    import tinh_toan
    tinh_toan.khoi_dong()
    from app import khoi_dong_nhac
    khoi_dong_nhac()
