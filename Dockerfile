# Sử dụng Python 3.11 bản rút gọn
FROM python:3.11-slim

# Chạy bằng tài khoản thường: lỗi trong ứng dụng không cho quyền root trong container
RUN useradd --uid 1000 app

# Tạo thư mục làm việc trong container
WORKDIR /app
RUN chown app /app

# Copy file requirements và cài đặt thư viện trước 
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy toàn bộ code còn lại vào container
COPY --chown=app . .
USER app

# Mở cổng 5000
EXPOSE 5000

# Lệnh chạy ứng dụng (số luồng, thời gian chờ nằm trong gunicorn.conf.py)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
