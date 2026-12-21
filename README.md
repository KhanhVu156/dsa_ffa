# 🎯 Chinh Hop Visualizer App (DT035)

> **Đồ án môn học Cấu trúc Dữ liệu và Giải thuật (INT13185)**  
> Học viện Công nghệ Bưu chính Viễn thông (PTIT)  
> Được thiết kế và mở rộng thành ứng dụng Web trực quan hoá thuật toán (Algorithm Visualizer) chuẩn Production, tích hợp kiến trúc **Distributed Caching**.

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Render-brightgreen)](https://chinh-hop-app.onrender.com/)
[![Python](https://img.shields.io/badge/Python-3.11-blue)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-Web%20Framework-lightgrey)](https://flask.palletsprojects.com/)
[![Redis](https://img.shields.io/badge/Redis-Cloud%20Caching-red)](https://redis.io/)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue)](https://www.docker.com/)

---

## 📑 THÔNG TIN ĐỒ ÁN & HƯỚNG DẪN ĐỐI CHIẾU (Theo Rubric)

### 1. Nhận diện

- **Họ và tên:** Vũ Duy Khánh
- **MSSV:** N24DCDT039
- **Lớp:** D24CQDT01-N
- **Mã đề:** DT035
- **Tên đề:** Liệt kê chỉnh hợp không lặp chập k của n phần tử
- **Đường dẫn phiếu:** `05_Minh_chung_cu_the_91_de_tai.docx` (Mục DT035)
- **Căn cứ giáo trình:** Chương 3, Bài tập chương 3, câu 22; vận dụng mục 3.2 (Thuật toán sinh kế tiếp) và 3.3 (Liệt kê bằng đệ quy); trang in 64, 71–72, 86; trang PDF 76, 83–84, 98.

### 2. Môi trường

- **Ngôn ngữ:** Python 3.11
- **Thư viện sử dụng:** `Flask==3.0.0` (Web Server), `Flask-Caching` & `redis` (Distributed Caching), `python-dotenv` (Quản lý biến môi trường), `pytest==7.4.0` (Kiểm thử), `gunicorn==21.2.0` (Triển khai).
- **Lệnh cài đặt (conda):** `conda env create -f environment.yml && conda activate chinh_hop` (hoặc `pip install -r requirements.txt` trong một môi trường Python 3.11 bất kỳ).
- **Giao diện:** Tailwind CSS v4 biên dịch bằng Tailwind CLI (Node.js 22 cài qua conda). Tệp CSS đã biên dịch `static/css/app.css` được commit sẵn nên chạy web **không cần** Node.js.

### 3. Lệnh

- **Chạy Ví dụ 1 (n=3, k=2):**
  `python -c "from logic import liet_ke_chinh_hop; print(liet_ke_chinh_hop(3, 2))"`
- **Chạy Ví dụ 2 (n=2, k=2):**
  `python -c "from logic import liet_ke_chinh_hop; print(liet_ke_chinh_hop(2, 2))"`
- **Lệnh nhập dữ liệu mới (Giao diện Web):**
  `python app.py` (Truy cập `http://localhost:5000/chinh-hop`).
- **Lệnh chạy toàn bộ kiểm thử (hiển thị chi tiết):**
  `pytest tests/test_logic.py -v -s`
- **Lệnh chạy đo đạc hiệu năng (Benchmark):**
  `python benchmark.py`

### 4. Quy ước

- **Input:** Hai số nguyên `n`, `k` thoả mãn `0 <= k <= n`. (Theo phiếu giới hạn `n <= 8`, hệ thống mở rộng giới hạn `n` động từ 8 đến 12 tuỳ chế độ để bảo vệ RAM).
- **Thứ tự chỉ số:** Thuật toán lõi sử dụng chỉ số 1-based (bắt đầu từ 1) để đồng bộ với giả mã trong giáo trình. Mảng `x` kích thước `k+1`, mảng `used` kích thước `n+1`.
- **Output:** Danh sách các mảng chỉnh hợp (VD: `[[1, 2], [1, 3]...]`), sắp xếp theo đúng thứ tự từ điển. Với trường hợp biên `k=0`, trả về danh sách chứa mảng rỗng `[[]]`.
- **Xử lý lỗi:** Nếu nhập `n < 0`, `k < 0`, `k > n` hoặc nhập chữ cái, Validator sẽ chặn không chạy thuật toán và hiển thị thông báo lỗi màu đỏ trên giao diện.

### 5. Minh chứng

- **Thư mục ảnh:** `docs/anh_ket_qua/` (Chứa đủ 11 ảnh minh chứng từ A01 đến A11).
- **Mã ca kiểm thử & Kết quả:** Chi tiết tại Chương 4 (Bảng 4.1, 4.2) trong file `BaoCao.docx`.
- **SHA chạy C (Commit tạo ra kết quả test):** `[c717343accf4aa32cec2dd37c2b1a3bf6a01c3b7]`
- **SHA nộp S (Commit cuối cùng):** Ghi chú chi tiết trong tệp `ThongTinNop.txt` nộp kèm trên Classroom.

---

## 📖 Giới thiệu

Ứng dụng web trực quan hoá bài toán **Liệt kê chỉnh hợp không lặp chập k của n phần tử**, được xây dựng bằng Flask. Ứng dụng không chỉ dừng ở việc hiển thị kết quả mà còn mô phỏng **từng bước chạy của thuật toán đệ quy quay lui (Backtracking)** thông qua hệ thống trace chi tiết.

Điểm nhấn kiến trúc của dự án là việc tích hợp **Redis Distributed Caching (Bộ nhớ đệm phân tán)** giúp giảm tải CPU cho Server khi có nhiều request trùng lặp. Kết hợp cùng **Kỹ thuật Unranking (Phân trang siêu tốc)**, **Xuất dữ liệu CSV theo luồng**, và khả năng **tự động Fallback** nếu mất kết nối Cloud.

---

## 🚀 Tính năng nổi bật

### 1. Kiến trúc Phân tán & Tối ưu hoá (System Architecture)

- **Redis Cloud Caching:** Sử dụng Upstash Redis để lưu đệm (cache) kết quả các phép toán nặng. Hỗ trợ đa tiến trình (Gunicorn Multi-workers) chia sẻ chung bộ nhớ đệm, giảm 90% thời gian phản hồi cho các request lặp lại.
- **Cơ chế Fallback thông minh:** Nếu biến môi trường `REDIS_URL` không tồn tại hoặc mất kết nối, hệ thống tự động chuyển sang dùng `SimpleCache` (RAM nội bộ) để đảm bảo ứng dụng không bao giờ bị sập.
- **Tối ưu I/O:** Kỹ thuật Streaming CSV (Generator) giúp xuất file hàng triệu dòng mà RAM tiêu thụ luôn ở mức $O(1)$.

### 2. Tối ưu hoá thuật toán lõi

- **Đệ quy quay lui (Backtracking):** Liệt kê chỉnh hợp không lặp chập k.
- **Sinh kế tiếp (Next Permutation):** Phương pháp không đệ quy dùng cho chế độ liệt kê hiệu năng cao.
- **Kỹ thuật Unranking:** Loại bỏ hoàn toàn chi phí duyệt `O(index)` cấu hình trước đó, giúp nhảy thẳng trực tiếp đến trang cần xem với độ phức tạp `O(k*n)`.
- **Kỹ thuật cắt nhánh (Branch and Bound):** Áp dụng khi có ràng buộc, kèm đo hiệu năng so sánh trực quan với phương pháp "Sinh rồi lọc".

### 3. Trực quan hoá (Visualizer) & Giới hạn động

- Mô phỏng từng bước chạy của thuật toán: `CALL`, `LOOP`, `SELECT`, `SKIP`, `SAVE`, `BACKTRACK`.
- **Điều khiển linh hoạt:** Bước trước / Bước tiếp / Tự động chạy / Đến cuối / Reset. Tốc độ (100ms – 2000ms).
- **Giới hạn `n` động thông minh:** Ràng buộc `n ≤ 8`; Chỉ liệt kê `n ≤ 10`; Học từng bước `n ≤ 11`; Chỉ đếm `n ≤ 12`.

### 4. Gia sư ảo - Quiz Động (Dynamic Quiz Generator)

- Tự động phân tích trạng thái của trace tại một bước ngẫu nhiên để sinh câu hỏi trắc nghiệm.
- Phản hồi trực quan: Tô xanh đáp án đúng, tô đỏ đáp án sai kèm giải thích chi tiết.

### 5. Kiểm tra tính đúng đắn (Validation)

- Chạy bộ test tự động đối chiếu với thư viện chuẩn `itertools`.
- **Thuật toán so sánh song song (zip_longest):** Tiêu tốn O(1) RAM.
- **Giới hạn `n ≤ 8` cho Validation:** Để đảm bảo không bị Timeout trên server Render Free.

### 6. Thư viện thuật toán (trang `/thuat-toan`)

Gói `thuat_toan/` cài đặt **112 thuật toán** bám theo **toàn bộ 7 chương giáo trình INT1306** (GT: nội dung chính, ví dụ, bài thực hành và bài tập cuối chương) cùng các chương của **Algorithms Notes for Professionals** (AN) không có trong giáo trình. Mỗi thuật toán là một bài học gồm ý tưởng, độ phức tạp, điểm cần nhớ, mã giả, mã Python, nút kiểm tra tính đúng trên dữ liệu ngẫu nhiên và phần chạy thử (tham số mặc định lấy đúng ví dụ trong sách), bảng lần vết, hình minh hoạ (bàn cờ, Sudoku, bản đồ A sao, cây nhị phân, bảng quy hoạch động) và API JSON. Bộ kiểm thử đối chiếu với số liệu in trong sách.

| Phần | Mô-đun | Nội dung chính | Số liệu đối chiếu (đã kiểm thử) |
| --- | --- | --- | --- |
| Chương 1 · Thuật toán cơ bản (9) | `ch1_co_ban.py` | Euclid, mảng, FizzBuzz, số nguyên tố, đoạn con lớn nhất (3 cách, Kadane), Fibonacci (đệ quy/ghi nhớ/lặp), tìm tuần tự, đếm cặp O(n²)/O(n log n)/băm, láng giềng gần nhất | Fibonacci đệ quy 2F−1 lời gọi, F₅₀ = 12 586 269 025 |
| Chương 2 · Sắp xếp & tìm kiếm (13) | `ch2_sap_xep.py` | Đổi chỗ, chọn, chèn, nổi bọt, nhanh (Hoare), cơ số; tìm tuyến tính/nhị phân/nội suy; bài tập; trộn dãy; k-NN có chuẩn hoá; top-K | Bảng 2.5–2.9, 2.12 |
| Chương 3 · Liệt kê, quay lui, nhánh cận (22) | `ch3_liet_ke.py` | Sinh kế tiếp, Hà Nội, n quân hậu, mã đi tuần (Warnsdorff), TSP, cái túi, Sudoku (MRV, LCV, forward checking, sinh đề), CSP tổng quát: tô màu, xếp lịch thi | Bảng 3.4 (n=8: 2 057 nút), TSP 13 700 → 499 nút, Sudoku 4 209 → 52 |
| Chương 4 · Các mô hình thuật toán (17) | `ch4_mo_hinh.py` | Chia để trị, tham lam (đổi tiền, chọn hoạt động, Huffman), quy hoạch động (LIS, cái túi, LCS, nhân chuỗi ma trận, edit distance), mô hình ngôn ngữ, Viterbi, HMM | 3⁴⁵ mod 10⁹+7 = 644 897 553, LCS “BCBA”, Viterbi 0,02352 |
| Chương 5 · Danh sách, ngăn xếp, hàng đợi (10) | `ch5_cau_truc.py` | Danh sách liên kết đơn/kép, Josephus, kiểm tra ngoặc, trung tố → hậu tố, hoàn tác, hàng đợi vòng, deque, cửa sổ trượt, mô phỏng hàng đợi, bộ nhớ phát lại | Ví dụ 5.1–5.5, Bài 17–18 |
| Chương 6 · Đồ thị (11) | `ch6_do_thi.py` | Biểu diễn, DFS/BFS, liên thông, hai phía, Dijkstra, Bellman–Ford, Floyd–Warshall, Prim, Kruskal, tô-pô, TPLT mạnh, luồng cực đại, Euler, A sao (8 hướng, địa hình, có trọng số, tham lam) | Ví dụ 6.1–6.3 (cây khung 28), Bảng 6.6: A sao 75 ô so với Dijkstra 114 ô |
| Chương 7 · Cây (12) | `ch7_cay.py` | BST (chèn/tìm/xoá 3 trường hợp), khôi phục cây, LCA, AVL (chèn, xoá), đống, vun đống, Fenwick, cây phân đoạn, cây quyết định (Gini/entropy, thuộc tính liên tục, rừng ngẫu nhiên), minimax, alpha-beta, cờ ca-rô | Bảng 7.2, Ví dụ 7.1–7.4, Bài 24 (gốc 30, cao 3), cờ ca-rô 549 946 → 18 297 nút |
| Bổ sung · Algorithms Notes (18) | `an_bo_sung.py` | Lập lịch có trọng số, xâu con chung, bộ nhớ đệm (FIFO/LIFO/LRU/LFU/LFD/FWF), giảm độ trễ, KMP, Rabin–Karp, băm, các thuật toán sắp xếp khác, giải phương trình, Jacobi/Gauss–Seidel, truy hồi tuyến tính, FFT, DTW, Bresenham, xoắn ốc, phủ đỉnh, đa luồng | AN 14.2 (lợi nhuận 17), AN 18.1 (FIFO 13, LFD 8 lần trượt), AN 54 (DTW = 1) |

Ghi chú khi đối chiếu sách:

- **AN 18.2 (máy bán vé)**: mã giả viết `while D > c`, sai khi D đúng bằng mệnh giá (ví dụ D = 20 sẽ không trả đồng 20); bản cài đặt dùng `≥`.
- **AN 53 (phủ đỉnh)**: mã giả của sách thường **không** cho ra một phủ đỉnh; trang thuật toán so sánh nó với xấp xỉ tỉ số 2, tham lam theo bậc và nghiệm tối ưu vét cạn.

---

## 🛠️ Công nghệ sử dụng

| Thành phần | Công nghệ |
| ------------ | ----------- |
| **Backend** | Python 3.11, Flask, SQLite3 |
| **Caching** | Redis (Upstash Cloud), Flask-Caching |
| **Frontend** | HTML5, Tailwind CSS v4 (Tailwind CLI), JavaScript thuần, chế độ sáng/tối |
| **Database** | SQLite (Local) |
| **Testing** | Pytest |
| **Deployment** | Docker, Docker Compose, Render |
| **Thuật toán** | Backtracking, Next Permutation, Branch & Bound, Generator, Unranking |

---

## 📂 Cấu trúc thư mục

```text
chinh_hop_app/
├── assets/
│   └── tailwind.css            # Nguồn Tailwind CSS v4 (bảng màu @theme, các lớp @apply)
├── static/
│   ├── css/app.css             # CSS đã biên dịch & nén (npm run build:css) — được commit
│   └── js/theme.js             # Bật/tắt chế độ tối
├── templates/
│   ├── _dau_html.html          # <head> dùng chung
│   ├── _dau_trang.html         # Thanh điều hướng dùng chung
│   ├── _danh_muc.html          # Danh mục thuật toán dùng chung (thanh bên)
│   ├── index.html              # Trang giới thiệu (landing page)
│   ├── chinh_hop.html          # Trang chỉnh hợp không lặp (visualizer, quiz)
│   └── thuat_toan.html         # Trang bài học
├── thuat_toan/                 # Gói 112 thuật toán
│   ├── __init__.py             # Gộp danh mục các chương, chay_thuat_toan()
│   ├── bai_giang.py            # Ý tưởng, độ phức tạp, điểm cần nhớ của từng bài; trích mã nguồn
│   ├── ma_gia.py               # Mã giả của từng bài
│   ├── mo_phong.py             # Mô phỏng từng dòng mã đang chạy và giá trị biến
│   ├── cau_hoi.py              # Tạo câu hỏi luyện tập ngẫu nhiên cho từng bài
│   ├── kiem_tra.py             # Kiểm tra tính đúng: đối chiếu với vét cạn / thư viện chuẩn
│   ├── _chung.py               # Đọc & kiểm tra tham số từ web
│   ├── ch1_co_ban.py … ch7_cay.py
│   └── an_bo_sung.py           # Phần bổ sung từ Algorithms Notes
├── docs/
│   └── anh_ket_qua/            # Chứa 11 ảnh minh chứng A01 - A11
├── tests/
│   ├── test_logic.py           # Bộ unit test chỉnh hợp (21 ca)
│   ├── test_ch1_co_ban.py … test_ch7_cay.py, test_an_bo_sung.py
│   └── test_danh_muc.py        # Mọi thuật toán chạy được với tham số mặc định, trang & API không lỗi
├── .env                        # Chứa biến môi trường REDIS_URL (Không push lên Git)
├── app.py                      # Flask server & APIs (Tích hợp Cache)
├── logic.py                    # Thuật toán lõi, trace, generator, unranking
├── benchmark.py                # Script đo đạc hiệu năng và test biên (assert)
├── environment.yml             # Môi trường conda (Python 3.11 + Node.js 22)
├── package.json                # Tailwind CLI (chỉ dùng khi sửa giao diện)
├── requirements.txt            # Danh sách thư viện Python
├── Dockerfile
└── docker-compose.yml
```

---

## ⚙️ Hướng dẫn cài đặt & Chạy

### Bước 1: Tạo môi trường conda

```bash
conda env create -f environment.yml
conda activate chinh_hop
```

*(Không dùng conda: tạo môi trường Python 3.11 rồi `pip install -r requirements.txt`.)*

### Bước 2: Cấu hình biến môi trường (Redis)

Tạo một file `.env` nằm ở thư mục gốc (ngang hàng với `app.py`) với nội dung:

```env
# Dùng link Upstash Cloud (Bắt buộc dùng rediss:// để bảo mật TLS)
REDIS_URL="rediss://default:mat_khau_cua_ban@singapore-xxx.upstash.io:6379"
```

*(Nếu không có Redis, hệ thống sẽ tự động chạy bằng RAM nội bộ `SimpleCache`).*

### Bước 3: Chạy chương trình

```bash
python app.py
```

Truy cập giao diện tại: **<http://localhost:5000>** (mô phỏng chỉnh hợp: **<http://localhost:5000/chinh-hop>**, thư viện thuật toán: **<http://localhost:5000/thuat-toan>**).

### Bước 4 (chỉ khi sửa giao diện): Biên dịch Tailwind CSS

```bash
npm install            # cài Tailwind CLI (Node.js đã có trong môi trường conda)
npm run watch:css      # tự biên dịch lại khi sửa templates/ hoặc assets/tailwind.css
npm run build:css      # bản nén cuối cùng -> static/css/app.css (nhớ commit tệp này)
```

Docker/Render không cần Node.js vì dùng sẵn `static/css/app.css`.

---

## 🧪 Chạy kiểm thử & Benchmark

> ⚠️ Lưu ý: Cần kích hoạt môi trường ảo (Conda/Venv) đã cài đủ thư viện trước khi chạy test.

**1. Chạy Unit Test (hiển thị log Input/Expected/Actual):**

```bash
pytest tests/test_logic.py -v -s
```

**Chạy toàn bộ kiểm thử (112 thuật toán, gồm chỉnh hợp, đối chiếu số liệu giáo trình):**

```bash
pytest tests/ -q
# hoặc không cần kích hoạt môi trường:
conda run -n chinh_hop python -m pytest tests/ -q
```

**2. Chạy đo đạc hiệu năng (Benchmark & Assert biên):**

```bash
python benchmark.py
```

---

## 🌐 RESTful API

### 1. Liệt kê chỉnh hợp (Có Cache)

`GET /api/permutations?n=3&k=2` (Giới hạn `n ≤ 8`).

### 2. Kiểm tra tính đúng đắn (Có Cache)

`GET /api/verify?n=4&k=2` (Giới hạn `n ≤ 8`).

### 3. Xuất dữ liệu CSV (Stream)

`GET /api/export?n=10&k=2&co_rang_buoc=0`

- **Điều kiện:** `n ≤ 12` (hoặc `n ≤ 8` nếu `co_rang_buoc=1`). Tổng số dòng ≤ 2.000.000. Nếu vi phạm trả về mã `400`.

### 4. Thuật toán bổ sung

- `GET /api/algorithms`: danh sách thuật toán và tham số.
- `GET /api/algorithms/<khoa>/trace`: các bước chạy từng dòng mã Python kèm giá trị biến (tối đa 1000 bước); `?ham=` để chỉ theo dõi từ một hàm.
- `GET /api/algorithms/<khoa>/quiz`: một câu hỏi trắc nghiệm ngẫu nhiên của bài, kèm đáp án và lời giải.
- `GET /api/algorithms/<khoa>/verify`: kiểm tra tính đúng của một thuật toán; thêm `?seed=<số>` để chạy lại đúng bộ dữ liệu cũ.
- `GET /api/algorithms/<khoa>?<tham số>`: chạy một thuật toán, ví dụ `/api/algorithms/hau?n=8`, `/api/algorithms/dijkstra`, `/api/algorithms/caro`, `/api/algorithms/tim_xau?van_ban=abcabd&mau=abd`. Tham số sai trả về `400`, khoá không tồn tại trả về `404`.

---

## ⚠️ Giới hạn & Lưu ý kỹ thuật

- **Giới hạn `n` linh hoạt**: Hệ thống tự động điều chỉnh giới hạn nhập `n` (từ 8 đến 12) tuỳ chế độ để bảo vệ RAM server Render. Render sẽ tự động "ngủ đông" (Spin down) nếu không có truy cập trong 15 phút, sử dụng **UptimeRobot** để ping giữ web luôn "thức".
- **Kỹ thuật Unranking**: Giúp thời gian tải bất kỳ trang nào đều rất nhanh, loại bỏ điểm yếu của `itertools.islice`.
- **Giới hạn xuất file CSV**: Hệ thống chặn không cho tải file nếu vượt quá 2.000.000 dòng (khoảng 50MB) để tránh tràn RAM (OOM) server 512MB.
- **Ràng buộc mặc định**: `not_first: 1` (A không đầu), `not_adjacent: (2, 3)` (B-C không cạnh).

---

## 🚢 Triển khai Online (Live Demo)

👉 **<https://chinh-hop-app.onrender.com/>**

## 👨‍💻 Tác giả

| Thông tin | Chi tiết |
| ----------- | ---------- |
| **Họ và tên** | Vũ Duy Khánh |
| **MSSV** | N24DCDT039 |
| **Lớp** | D24CQDT01-N |
| **Môn học** | Cấu trúc Dữ liệu và Giải thuật (INT13185) |
| **Học viện** | Học viện Công nghệ Bưu chính Viễn thông (PTIT) |

---

## 📝 License

Dự án phục vụ mục đích học tập trong khuôn khổ môn học INT13185 – PTIT.
