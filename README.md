# IT - Electrical Engineering FFA: web học IT, an ninh mạng và điện tử cho sinh viên

> **Đồ án môn học Cấu trúc Dữ liệu và Giải thuật (INT13185)**  
> Học viện Công nghệ Bưu chính Viễn thông (PTIT)  
> Sáu môn: **IT**, **An ninh mạng**, **Electrical Engineering**, **Lập trình nhúng**, **TinyML** và **Kỹ sư AI**. Gồm **290 bài học có mã**: 40 bài về **SQL, Git, Docker và hệ điều hành**, 62 bài lập trình **Python**, **C** và **C++** từ nhập môn tới nâng cao, 15 bài **kiến trúc máy tính**, 112 bài thuật toán bám theo giáo trình INT1306 và Algorithms Notes for Professionals (có mã **Python, C++ và Rust**), và 61 bài **Hacking** (Linux, mạng, bảo mật và các chuẩn 2025–2026; chỉ mô phỏng, không có công cụ tấn công thật). Mỗi bài có mã giả, **mô phỏng từng dòng mã kèm mô hình 2D**, phần chạy thử, kiểm tra tính đúng và câu hỏi luyện tập. Thêm **493 bài tập** tự viết mã, chấm ngay trên trình duyệt, và **21 thử thách CTF** trên ứng dụng giả lập. Phần điện tử có **136 bài** (từ nhập môn mạch điện tới vi mạch) mô phỏng bằng mạch điện (không phải mã) và **134 bài tập** tính mạch. Có thêm **371 bài đọc có mã chạy ngay trên trang**: 19 bài **Rust**, 27 bài **lập trình từ con số 0**, 52 bài **khoa học máy tính và phỏng vấn**, 138 bài **lập trình nhúng** (mỗi bài có mã C/C++ hoặc Rust và mạch mô phỏng, trong đó 10 bài **Rust cho nhúng**), 30 bài **TinyML**, 32 bài **kỹ sư AI** (LLM, RAG, tác tử, MCP, tinh chỉnh, suy diễn, đánh giá, an toàn, chi phí; mã chạy với mô hình giả lập, kèm 44 bài tập chấm tự động), 16 bài **prompt engineering cho lập trình viên và người thiết kế vi mạch** (kèm 18 bài tập), 25 bài **DevOps** (Linux, Bash, mạng, CI/CD, IaC, Kubernetes, giám sát; kèm 28 bài tập), 11 bài **harness engineering** (phần bao quanh mô hình để tác tử AI làm việc đáng tin; kèm 14 bài tập), 21 bài **kỹ sư an ninh mạng** theo 12 chặng (kèm 23 bài tập, chỉ phòng thủ); và **12 bài tiếng Anh cho kĩ sư**. Giao diện và nội dung có **tiếng Việt và tiếng Anh**.

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Render-brightgreen)](https://dsa-ffa.onrender.com/)
[![Python](https://img.shields.io/badge/Python-3.11-blue)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-Web%20Framework-lightgrey)](https://flask.palletsprojects.com/)
[![Redis](https://img.shields.io/badge/Redis-Cloud%20Caching-red)](https://redis.io/)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue)](https://www.docker.com/)

---

## 📑 THÔNG TIN DỰ ÁN & HƯỚNG DẪN ĐỐI CHIẾU

### 1. Nhận diện

- **Họ và tên:** Vũ Duy Khánh
- **MSSV:** N24DCDT039
- **Lớp:** D24CQDT01-N
- **Tên dự án:** IT - Electrical Engineering FFA
- **Nguồn gốc:** Phát triển từ đồ án mã đề DT035 "Liệt kê chỉnh hợp không lặp chập k của n phần tử". Bài gốc nay là bài "Chỉnh hợp không lặp" ở Chương 3 (có ràng buộc và nhảy thẳng tới dãy thứ m); địa chỉ cũ `/chinh-hop` tự chuyển sang bài đó.
- **Hướng dẫn cài đặt IDE và môi trường (`/cai-dat`):** hướng dẫn cho Windows, Ubuntu và macOS: VS Code, extension, MSYS2/GCC/Clang, Rust, Python, Miniconda, STM32 và ESP-IDF; mỗi lệnh có nút chép. **Tài liệu tham khảo (`/tai-lieu`):** tên đầy đủ của các sách viết tắt và những bài học dùng từng sách.
- **Căn cứ nội dung:** Giáo trình Cấu trúc dữ liệu và Giải thuật INT1306 (viết tắt **GT**, đủ 7 chương) và Algorithms Notes for Professionals (viết tắt **AN**). Phần SQL, Git, Docker, hệ điều hành theo tài liệu chính thức của PostgreSQL 19, SQLite, Git, Docker và OSTEP 1.10; nhập môn mạch điện theo James Fiore (DC 1.0.14, AC 1.1.13) và Tony Kuphaldt (bản 5). Phần nhập môn theo Learn Python The Hard Way, bản 3 (**LP**) và Learn C the Hard Way (**LC**); Python nâng cao theo Python Crash Course, bản 3 (**PC**) và Serious Python (**SP**); C++ hiện đại theo A Tour of C++, bản 2 (**TC**) và Effective Modern C++ (**EM**); kiến trúc máy tính theo Patterson & Hennessy (**PH**) và Patt & Patel (**PP**); phần bài tập theo "300 bài code thiếu nhi". Lời giảng và đề bài được viết lại, không chép từ sách. Mỗi bài đều ghi rõ mục tham chiếu trong sách.

### 2. Môi trường

- **Ngôn ngữ:** Python 3.11
- **Thư viện sử dụng:** `Flask==3.0.0` (Web Server), `Flask-Caching` & `redis` (Distributed Caching), `python-dotenv` (Quản lý biến môi trường), `pytest==7.4.0` (Kiểm thử), `gunicorn==27.0.1` (Triển khai).
- **Lệnh cài đặt (conda):** `conda env create -f environment.yml && conda activate chinh_hop` (hoặc `pip install -r requirements.txt` trong một môi trường Python 3.11 bất kỳ).
- **Giao diện:** Tailwind CSS v4 biên dịch bằng Tailwind CLI (Node.js 22 cài qua conda). Tệp CSS đã biên dịch `static/css/app.css` được commit sẵn nên chạy web **không cần** Node.js.

### 3. Lệnh

- **Chạy web:**
  `python app.py` (Truy cập `http://localhost:5000`).
- **Chạy một bài từ dòng lệnh, ví dụ 1 (Euclid, UCLN của 48 và 36):**
  `python -c "from thuat_toan import chay_thuat_toan; print(chay_thuat_toan('euclid', {'a': 48, 'b': 36})['so_luong'])"`
- **Ví dụ 2 (8 quân hậu, 92 nghiệm):**
  `python -c "from thuat_toan import chay_thuat_toan; print(chay_thuat_toan('hau', {'n': 8})['so_luong'])"`
- **Lệnh chạy toàn bộ kiểm thử:**
  `python -m pytest tests/ -q`
- **Lệnh chạy đo đạc hiệu năng phần chỉnh hợp (Benchmark):**
  `python benchmark.py`

### 4. Quy ước

- **Input:** Mỗi bài có ô nhập riêng với giá trị mặc định chạy được ngay. Dãy số cách nhau bởi dấu cách hoặc dấu phẩy (`8 3 5 1`); cạnh đồ thị viết `đỉnh-đỉnh` hoặc `đỉnh-đỉnh:trọng số` (`0-1:4, 1-2:3`).
- **Khoá bài học:** Mỗi bài có một khoá ngắn (`euclid`, `dijkstra`, `avl`…), dùng chung cho địa chỉ trang `/thuat-toan?algo=<khoá>` và API.
- **Output:** Kết quả chính, công thức hoặc nhận xét, danh sách chi tiết; tuỳ bài có thêm bảng lần vết và hình minh hoạ.
- **Xử lý lỗi:** Tham số sai kiểu hoặc vượt giới hạn sẽ không được chạy. Trang hiện thông báo lỗi màu đỏ, API trả về mã `400`.

### 5. Minh chứng

- **Kiểm thử tự động:** 6207 ca kiểm thử trong `tests/`, đối chiếu với số liệu in trong sách, thư viện chuẩn và cách vét cạn. 224 chương trình C++ và Rust, 19 chương trình C, 12 chương trình C++ hiện đại và 31 chương trình Python của phần lập trình, cùng lời giải Rust của mọi bài tập viết mã, được chạy và so kết quả. GitHub Actions chạy lại toàn bộ mỗi khi đẩy lên `main`.
- **Kiểm tra trên web:** Nút **Chạy kiểm tra** ở mỗi bài chạy thuật toán trên dữ liệu ngẫu nhiên và so với một cách tính độc lập.
- **Phiên bản nộp của đồ án gốc:** commit `735da82`.

---

## 📖 Giới thiệu

Đây là ứng dụng web giúp sinh viên **học IT, an ninh mạng và điện tử bằng cách tự chạy thử**, được xây dựng bằng Flask. Mỗi bài học có mã đi từ ý tưởng, mã giả đến mã nguồn. Người học nhập dữ liệu của mình, xem kết quả, rồi theo dõi **từng dòng mã Python đang chạy** cùng giá trị các biến và mô hình 2D của dữ liệu.

Mô phỏng được ghi lại từ chính lần chạy thật của mã Python hiển thị trên trang. Nhờ vậy cả 290 bài dùng chung một bộ mô phỏng, và đổi dữ liệu là các bước đổi theo.

---

## 🚀 Tính năng nổi bật

### 1. Bài học (trang `/thuat-toan`)

- **Nội dung:** Ý tưởng, độ phức tạp, điểm cần nhớ, mã giả và mã nguồn.
- **Nhiều ngôn ngữ lập trình:** Ở bài thuật toán, chọn Python, C++ hoặc Rust ở phần mã nguồn; trang nhớ lựa chọn khi sang bài khác. Bản C++ và Rust là chương trình đầy đủ, chép về là chạy được với dữ liệu mẫu. Bài C có chương trình C, bài C++ hiện đại có chương trình C++, bài Python có thẻ **Chương trình đầy đủ**.
- **Chạy thử:** Nhập dữ liệu của bạn hoặc dùng giá trị mặc định, phần lớn lấy từ ví dụ trong sách.
- **Kết quả trực quan:** Bảng lần vết và hình minh hoạ (bàn cờ, Sudoku, bản đồ A sao, cây nhị phân, bảng quy hoạch động).

### 2. Mô phỏng 2D và từng dòng mã

- Nằm ngay đầu mỗi bài học và tự tải sẵn; bấm **Chạy mô phỏng** để xem. Mỗi lần mở, trang chủ tự chạy một bài ngẫu nhiên.
- Tô sáng dòng Python sắp chạy, hiện giá trị các biến và làm nổi biến vừa thay đổi.
- **Mô hình 2D:** Vẽ lại dữ liệu ở từng bước: cột và ô của mảng (kèm vị trí các biến chỉ số), bảng quy hoạch động, đồ thị, cây, danh sách liên kết, bàn cờ, tháp Hà Nội, bản đồ. Phần vừa thay đổi được tô màu, cột của mảng trượt từ chỗ cũ sang chỗ mới.
- **Điều khiển linh hoạt:** Chạy / Tạm dừng / Bước trước / Bước sau, ba mức tốc độ và thanh kéo tới bước bất kỳ.
- **Cả C, C++ và Rust:** chọn thẻ ngôn ngữ thì mô phỏng chạy trên chính bản đó. 255 chương trình được chạy thật dưới gdb rồi ghi lại từng bước (tối đa 400), dùng dữ liệu viết trong mã nên không đổi theo dữ liệu nhập. Ô chưa có giá trị hiện `?`, con trỏ hiện dạng `&a[2]`.
- **Theo dõi từ một hàm:** Với bài có nhiều hàm, chọn hàm cần xem để bỏ qua phần chạy trước đó.

### 3. Luyện tập với câu hỏi ngẫu nhiên

- Ba dạng câu hỏi: tính tay trên số liệu ngẫu nhiên, điền dòng còn thiếu trong mã giả, nhận diện ý tưởng thuật toán.
- Phản hồi trực quan: Tô xanh đáp án đúng, tô đỏ đáp án sai kèm lời giải, đếm và lưu số câu trả lời đúng của từng bài.

### 4. Bài tập tự viết mã (trang `/bai-tap`)

- 70 bài gắn với từng bài học thuật toán: có mức khó, hai gợi ý, liên kết hai chiều với bài học.
- 41 bài SQL, Git, Docker và hệ điều hành.
- 25 bài cho người mới và khoa học máy tính: bộ đệm LRU, trie, mã Huffman, UTF-8, luồng cực đại, Raft, băm nhất quán…
- 20 bài an ninh mạng, đều là đọc dữ liệu, tính toán và phòng thủ: chấm điểm CVSS 3.1, OTP, soát JWT, tường lửa, chính sách IAM, giới hạn tốc độ, đọc gói DNS, cây Merkle…
- 33 bài nhúng: thanh ghi, CRC, máy trạng thái, I2C, CAN, MQTT, bộ lọc FIR, Goertzel, giải điều chế 2-FSK, LUT4, FIFO mã Gray, ngắt NVIC, lập lịch RM, tuổi thọ pin, đo bằng bộ đếm chu kỳ. Trang mở sẵn ngôn ngữ C và có lời giải mẫu cả C lẫn Python.
- 34 bài **Rust**: quyền sở hữu, mượn, trait, vòng đời, iterator, `Rc<RefCell>`, luồng, executor async, thanh ghi kiểu PAC, driver I2C generic, hàng đợi ngắt… Ô soạn có sẵn mã mở đầu; 7 bài cho mã không biên dịch được để người học đọc lỗi (E0382, E0502…) rồi sửa. Mọi bài tập viết mã khác cũng có lời giải mẫu bằng Rust.
- 28 bài **DevOps**, 14 bài **harness engineering**, 23 bài **kỹ sư an ninh mạng**: xếp pod, tính QoS, ngân sách lỗi, plan của IaC, quyền chạy lệnh của tác tử, chuẩn hoá log, luật Sigma, ưu tiên vá theo CISA BOD 26-04…
- 6 bài vá lỗ hổng: sửa một chương trình có sẵn lỗi (SQL injection, thoát thư mục, XSS, tiêm lệnh, IDOR, SSRF).
- **CTF (`/ctf`):** 21 thử thách đọc nhật ký, mật mã và ứng dụng web giả lập; dữ liệu và cờ sinh riêng cho từng người từ `SECRET_KEY`, máy chủ không lưu gì.
- 137 bài từ "300 bài code thiếu nhi", mỗi bài có đề, mô tả input/output, ví dụ và bộ test ngẫu nhiên.
- **Viết Python, C, C++ hoặc Rust tại chỗ:** Python, C và C++ chạy ngay trong trình duyệt (Web Worker riêng, có giới hạn thời gian), không gửi lên máy chủ. Python dùng Pyodide, lần đầu tải khoảng 10 MB; C17 và C++20 dùng Clang bản WebAssembly, lần đầu tải khoảng 25 MB. Rust được gửi tới Rust Playground (`play.rust-lang.org`, của Dự án Rust) để dịch và chạy, vì chưa có rustc bản web đủ tin cậy; trang có ghi rõ điều này. Các bài vá lỗ hổng chỉ có Python.
- **Ô soạn mã có tô màu**, nhớ bản nháp theo từng ngôn ngữ và giữ 20 lần chấm gần nhất để mở lại.
- **Ngôn ngữ khác:** Lấy bộ input của trang, chạy trên máy của bạn rồi dán output vào để so. Trang chỉ ra dòng sai đầu tiên.

### 5. Lưu tiến trình học

- Bấm **Đánh dấu đã học** ở cuối bài: danh mục hiện dấu ✓ và số bài đã học của từng chương.
- Trang chủ có nút **Học tiếp bài gần nhất**.
- **Học thử:** Khách học được cả 290 bài không cần tài khoản; tiến trình lưu trong trình duyệt (`localStorage`), không gửi lên máy chủ.
- **Lộ trình (`/lo-trinh`):** 19 lộ trình: IT (Người mới, Rust từ đầu, Thi cuối kỳ INT1306, Phỏng vấn, Công cụ của lập trình viên, Kỹ sư DevOps), An ninh mạng (Kỹ sư an ninh mạng 12 chặng, An toàn thông tin), Electrical Engineering (Nhập môn mạch điện, Vi điều khiển, Lập trình nhúng, Rust cho nhúng, TinyML, Kỹ sư AI, Prompt engineering, Harness engineering, Mạch số, Op-amp và mạch tương tự, Thiết kế vi mạch CMOS tương tự), bài nên học trước ở mỗi bài học và danh sách nên ôn lại.
- **Xoá tài khoản (`/tai-khoan`):** chủ tài khoản tự xoá bằng mật khẩu. Tài khoản không đăng nhập 30 ngày bị xoá tự động: email báo thứ nhất ở ngày 23, thứ hai ở ngày 29, mỗi email có nút giữ lại. Chỉ xoá khi Brevo xác nhận thư báo trước **đã tới hộp thư**; không tới được (gõ sai email) thì giữ tới 180 ngày.
- **Xác minh email:** đăng ký xong nhận liên kết xác minh. Chưa xác minh thì trang nào cũng hiện dòng nhắc, sửa được email ở `/tai-khoan`.
- **Hỏi đáp (`/hoi-dap`):** đặt câu hỏi gắn với bài học, bài tập hoặc CTF; mỗi người tối đa 20 bài một ngày; người viết và người quản trị xoá được.
- **Bảng xếp hạng CTF (`/ctf/xep-hang`):** chỉ tính cờ do máy chủ kiểm tra, và chỉ hiện người đã tự đặt tên hiển thị. Bài tập chấm trong trình duyệt nên không tính điểm.
- **Quản trị (`/quan-tri`):** lỗi JavaScript trên máy người học, lỗi máy chủ (gộp lỗi giống nhau, email báo tối đa một lần mỗi ngày cho mỗi lỗi), tin báo lỗi, tải bản sao lưu.
- **Báo lỗi (`/bao-loi`):** lưu vào bảng `bao_loi` và gửi tới `EMAIL_GUI` nếu đã cấu hình email.
- **Riêng tư (`/rieng-tu`)**, `sitemap.xml`, `robots.txt` và ảnh xem trước khi chia sẻ liên kết.
- **Tài khoản:** Đăng ký / đăng nhập bằng email và mật khẩu. Tiến trình học thử được gộp vào tài khoản và đồng bộ giữa các máy.
- **Quên mật khẩu:** Gửi liên kết đặt lại qua email, dùng một lần, hết hạn sau 1 giờ. Mỗi email và mỗi địa chỉ IP xin được tối đa 5 lần một ngày. Đổi mật khẩu xong thì mọi thiết bị cũ bị đăng xuất.
- **Lịch học:** Trang `/lich-hoc` đặt tối đa 14 buổi lặp lại hằng tuần (giờ Việt Nam), chọn nội dung và nhắc trước 10 phút tới 1 ngày. Email nhắc kèm bài kế tiếp chưa học. Phải bấm xác nhận trong email một lần thì mới được nhắc; mỗi email nhắc có liên kết tắt.

### 6. Electrical Engineering, công cụ và tiếng Anh

- **Tìm kiếm:** ô tìm kiếm ở đầu mọi trang (phím `/` hoặc `Ctrl + K`), gõ có dấu hay không dấu, tiếng Việt hay tiếng Anh đều ra. Mã ở `tim_kiem.py`.
- **Trình biên dịch (`/trinh-bien-dich`):** viết và chạy Python, C, C++, Rust, SQL. **Xem thuật toán chạy (`/xem-thuat-toan`):** dán mã Python, xem từng dòng kèm hình vẽ dữ liệu. Mã của người học không bao giờ chạy trên máy chủ của trang.
- **Dựng mạch điện (`/dung-mach`):** đặt linh kiện, nối dây, đổi giá trị rồi xem dòng điện, điện áp; chép liên kết để chia sẻ mạch. Đặt được bo Arduino Uno R3, STM32F103 (Blue Pill), ESP32-S3, ESP32-C3, ESP32-C5 và viết mã cho bo bằng C++ kiểu Arduino, Rust hoặc MicroPython (chỉ ESP32). Mã đó chạy trong trình duyệt với đồng hồ ảo, không đúng tới từng chu kỳ. Số liệu chân lấy từ datasheet, nằm ở `static/js/bo_mach.js`.
  - **Linh kiện số và cảm biến:** LCD 16×2 và OLED qua I2C, MPU6050, EEPROM, DHT22, HC-SR04, encoder, servo, động cơ DC, LED WS2812, LED 7 đoạn, 74HC595, DAC, ADC SPI MCP3004, GPS, biến trở, bộ trộn tần cho SDR, cổng logic, flip-flop, bộ đếm và LUT4 cho FPGA. Mã nguồn ở `static/js/linh_kien.js`.
  - **Dao động ký 4 kênh:** chỉnh thời gian và biên độ, trigger, AC/DC, phổ FFT, chế độ X–Y, tự đo tần số, độ rộng xung, đỉnh – đỉnh. **Virtual terminal:** xem UART dạng chữ hoặc hệ 16, gõ gửi ngược lại cho bo, báo lỗi khung khi sai tốc độ baud.
  - **Firmware thật:** Uno chạy tệp `.hex` trên bộ giả lập ATmega328P (avr8js), Blue Pill chạy `.hex`, `.elf`, `.bin` trên bộ giả lập Cortex-M3 và ngoại vi STM32F103 viết riêng (`static/js/may_arm.js`, `stm32f1.js`). Có 11 firmware dựng sẵn kèm mã nguồn: thanh ghi, HAL, FreeRTOS, đo chu kỳ bằng DWT, HardFault và watchdog, Rust (stm32f1xx-hal, ngắt, RTIC, Embassy). Mở được firmware của bạn, tối đa 8 MB. Chưa giả lập USB, CAN, RTC của STM32 và firmware ESP32.
  - **Wi-Fi ảo cho ESP32:** quét mạng, HTTP, HTTPS, MQTT và ngủ sâu bằng C++ hoặc MicroPython; mọi thứ nằm trong trang, không có gói tin nào ra Internet.
  - **25 mạch mẫu** chạy được ngay, ở `static/js/mach_mau.js`.
- **Bản đồ kiến thức (`/ban-do`):** sơ đồ tư duy của mọi môn và chương, mở ra thu vào được, bấm vào bài là tới.
- **Bên trong máy tính (`/mo-hinh-may-tinh`):** 8 mô hình 2D (bo mạch, CPU, ALU, RAM, cache, đường ống, ổ đĩa, ngắt) chạy từng bước. Mã ở `static/js/may_tinh.js`.
- **Bài đọc (`bai_doc/`):** mỗi tệp `.txt` là một chương, song ngữ; `nguon.py` là danh sách nguồn kiểm chứng, `mach.txt` là mạch và mã Arduino của từng bài nhúng. `tests/test_bai_doc.py` giữ bảng đối chiếu với tài liệu gốc để không sót mục nào.
- **Vi mạch (`/electrical-engineering`):** 136 bài về nhập môn mạch điện, vi điều khiển, mạch số, Verilog, op-amp, CMOS tương tự, transistor lưỡng cực, đáp ứng tần số, hồi tiếp và nhiễu. Người học bấm công tắc, đổi điện trở, tụ điện, transistor rồi xem dòng điện chạy, số đo và đồ thị đổi theo. Mọi phép tính nằm ở `static/js/mach.js`.
- **Bài tập tính mạch:** 134 bài, số liệu ngẫu nhiên; có lời giải từng bước và mạch dựng đúng số của đề để kiểm lại.
- **Tiếng Anh cho kĩ sư (`/tieng-anh`):** 12 bài đọc kèm thuật ngữ, phát âm bằng giọng đọc của trình duyệt, bài chọn từ và điền từ.

### 7. Kiểm tra tính đúng đắn (Validation)

- Mỗi bài chạy trên nhiều bộ dữ liệu ngẫu nhiên rồi đối chiếu với vét cạn, thư viện chuẩn hoặc một cách tính khác.
- Mỗi lần kiểm tra có mã `seed` để chạy lại đúng bộ dữ liệu cũ.

### 8. Giao diện & bộ nhớ đệm

- Chế độ sáng/tối, dùng được trên điện thoại và máy tính, có danh mục bài theo chương.
- **Song ngữ:** Nút **English / Tiếng Việt** ở đầu trang đổi toàn bộ nội dung bài học, câu hỏi, kết quả và chú thích trong mã Python. Tên biến và dữ liệu mẫu giữ nguyên tiếng Việt.
- **Chuyển trang:** Trang cũ mờ hẳn rồi trang mới mới hiện, nên hai trang không chồng bóng; đầu trang và danh mục đứng yên. Bài sau vào từ bên phải, bài trước vào từ bên trái. Rê chuột vào liên kết thì trình duyệt tải trước trang đó (Chrome, Edge). Máy đang bật giảm chuyển động thì không có hiệu ứng.
- **Giấy phép của firmware mẫu:** FreeRTOS (MIT), HAL của ST (BSD-3), CMSIS (Apache 2.0), lõi Arduino (LGPL 2.1), crate Rust (MIT/Apache); xem `static/firmware/GIAY-PHEP.txt`.
- **Phong cách thiết kế:** 8-bit, lấy màu từ màn LCD 1602 (nền sáng: xanh lá nhạt, nền tối: xanh dương). Quy tắc nằm trong `DESIGN.md`, viết theo khung của [awesome-design-md](https://github.com/VoltAgent/awesome-design-md). Tiêu đề và nút dùng phông pixel VT323 (có đủ dấu tiếng Việt), chữ đọc dài vẫn là Inter. Hình 8×8 của mỗi môn vẽ từ 8 byte trong `templates/_hinh8.html`, biểu tượng sáng/tối của [Lucide](https://github.com/lucide-icons/lucide) (ISC, `static/giay-phep-lucide.txt`), phông VT323, Inter và Geist Mono đặt sẵn trong `static/fonts/` (giấy phép OFL).
- **Redis Cloud Caching (tuỳ chọn):** Lưu đệm kết quả tới 24 giờ. Nếu lúc khởi động không có `REDIS_URL` hoặc không kết nối được, ứng dụng dùng `SimpleCache` (RAM nội bộ).

### 9. Chịu tải và bảo mật

- **Tính toán tách khỏi web:** `tinh_toan.py` chạy thuật toán trong các tiến trình con, mỗi việc tối đa 3 giây CPU và 384 MB bộ nhớ. Dữ liệu quá nặng thì báo lỗi, web vẫn phục vụ người khác.
- **Không tính lại:** Kết quả được lưu đệm; nhiều người mở cùng một dữ liệu thì chỉ tính một lần. Kết quả dài chỉ gửi 500 dòng đầu.
- **Giới hạn theo IP:** Mỗi IP có 60 giây CPU, hồi lại 0,5 giây sau mỗi giây. Vượt mức trả về `429`, máy chủ hết chỗ trả về `503`.
- **nginx phía trước (Docker):** Chặn kết nối gửi nhỏ giọt và gửi dồn dập trước khi tới ứng dụng.
- **Chống chèn mã:** SQL dùng tham số `?`, HTML tự thoát ký tự, Content-Security-Policy chỉ cho chạy mã của trang.
- **Tài khoản:** Mật khẩu băm bằng scrypt, giới hạn số lần thử theo IP và email, chặn yêu cầu gửi từ trang khác (CSRF).
- **Bí mật:** `REDIS_URL`, `DATABASE_URL`, `SECRET_KEY`, `BREVO_API_KEY` chỉ đọc từ biến môi trường; `.env` không nằm trong Git và trong image.

### 10. Danh sách bài học

Gói `thuat_toan/` cài đặt **290 bài**: 40 bài SQL, Git, Docker và hệ điều hành, 62 bài lập trình Python, C và C++, 15 bài kiến trúc máy tính, 112 bài bám theo **toàn bộ 7 chương giáo trình INT1306** (GT: nội dung chính, ví dụ, bài thực hành và bài tập cuối chương) cùng các chương của **Algorithms Notes for Professionals** (AN), và 61 bài **Hacking** về Linux, mạng và bảo mật (hoàn toàn mô phỏng trong bộ nhớ, không có mã tấn công chạy thật).

| Phần | Mô-đun | Nội dung chính | Số liệu đối chiếu (đã kiểm thử) |
| --- | --- | --- | --- |
| Nhập môn · Lập trình với Python (19) | `ch0_python.py` | Phép tính, biến, chuỗi, f-string, nhập liệu, tệp, hàm, logic, if, vòng lặp, danh sách, từ điển, lớp, kế thừa, máy trạng thái, kiểm thử, tách từ, phân tích câu, trang web | LP Bài 1–52 (trừ các bài ôn 22, 23, 26, 37), viết lại theo Python 3 |
| Nhập môn · Python nâng cao (12) | `ch0_python_nc.py` | List comprehension, *args/**kwargs, decorator, generator, ngoại lệ, with, JSON, múi giờ, MRO và super(), lru_cache, asyncio, mô phỏng ngẫu nhiên | PC, SP; so với `inspect.signature`, `json`, `type.mro()`, `functools.lru_cache` |
| Nhập môn · Lập trình cơ bản với C (19) | `ch0_nhap_mon.py` | printf, kiểu dữ liệu, toán tử, if/switch, vòng lặp, mảng, chuỗi, hàm, con trỏ, struct, heap/stack, con trỏ hàm, mảng động, lập trình phòng thủ | LC, chương trình C biên dịch và chạy lại khi kiểm thử |
| Nhập môn · C++ hiện đại (12) | `ch0_cpp.py` | Khởi tạo, RAII, hàm ảo và vtable, template, suy kiểu, std::forward, move, unique_ptr, shared_ptr/weak_ptr, lambda, thuật toán chuẩn, luồng và atomic | TC, EM; mỗi bài có chương trình C++17 biên dịch và chạy khi kiểm thử |
| Chương 1 · Thuật toán cơ bản (9) | `ch1_co_ban.py` | Euclid, mảng, FizzBuzz, số nguyên tố, đoạn con lớn nhất (3 cách, Kadane), Fibonacci (đệ quy/ghi nhớ/lặp), tìm tuần tự, đếm cặp O(n²)/O(n log n)/băm, láng giềng gần nhất | Fibonacci đệ quy 2F−1 lời gọi, F₅₀ = 12 586 269 025 |
| Chương 2 · Sắp xếp & tìm kiếm (13) | `ch2_sap_xep.py` | Đổi chỗ, chọn, chèn, nổi bọt, nhanh (Hoare), cơ số; tìm tuyến tính/nhị phân/nội suy; bài tập; trộn dãy; k-NN có chuẩn hoá; top-K | Bảng 2.5–2.9, 2.12 |
| Chương 3 · Liệt kê, quay lui, nhánh cận (22) | `ch3_liet_ke.py` | Sinh kế tiếp, Hà Nội, n quân hậu, mã đi tuần (Warnsdorff), TSP, cái túi, Sudoku (MRV, LCV, forward checking, sinh đề), CSP tổng quát: tô màu, xếp lịch thi | Bảng 3.4 (n=8: 2 057 nút), TSP 13 700 → 499 nút, Sudoku 4 209 → 52 |
| Chương 4 · Các mô hình thuật toán (17) | `ch4_mo_hinh.py` | Chia để trị, tham lam (đổi tiền, chọn hoạt động, Huffman), quy hoạch động (LIS, cái túi, LCS, nhân chuỗi ma trận, edit distance), mô hình ngôn ngữ, Viterbi, HMM | 3⁴⁵ mod 10⁹+7 = 644 897 553, LCS “BCBA”, Viterbi 0,02352 |
| Chương 5 · Danh sách, ngăn xếp, hàng đợi (10) | `ch5_cau_truc.py` | Danh sách liên kết đơn/kép, Josephus, kiểm tra ngoặc, trung tố → hậu tố, hoàn tác, hàng đợi vòng, deque, cửa sổ trượt, mô phỏng hàng đợi, bộ nhớ phát lại | Ví dụ 5.1–5.5, Bài 17–18 |
| Chương 6 · Đồ thị (11) | `ch6_do_thi.py` | Biểu diễn, DFS/BFS, liên thông, hai phía, Dijkstra, Bellman–Ford, Floyd–Warshall, Prim, Kruskal, tô-pô, TPLT mạnh, luồng cực đại, Euler, A sao (8 hướng, địa hình, có trọng số, tham lam) | Ví dụ 6.1–6.3 (cây khung 28), Bảng 6.6: A sao 75 ô so với Dijkstra 114 ô |
| Chương 7 · Cây (12) | `ch7_cay.py` | BST (chèn/tìm/xoá 3 trường hợp), khôi phục cây, LCA, AVL (chèn, xoá), đống, vun đống, Fenwick, cây phân đoạn, cây quyết định (Gini/entropy, thuộc tính liên tục, rừng ngẫu nhiên), minimax, alpha-beta, cờ ca-rô | Bảng 7.2, Ví dụ 7.1–7.4, Bài 24 (gốc 30, cao 3), cờ ca-rô 549 946 → 18 297 nút |
| Bổ sung · Algorithms Notes (18) | `an_bo_sung.py` | Lập lịch có trọng số, xâu con chung, bộ nhớ đệm (FIFO/LIFO/LRU/LFU/LFD/FWF), giảm độ trễ, KMP, Rabin–Karp, băm, các thuật toán sắp xếp khác, giải phương trình, Jacobi/Gauss–Seidel, truy hồi tuyến tính, FFT, DTW, Bresenham, xoắn ốc, phủ đỉnh, đa luồng | AN 14.2 (lợi nhuận 17), AN 18.1 (FIFO 13, LFD 8 lần trượt), AN 54 (DTW = 1) |
| Kiến trúc máy tính (15) | `kien_truc.py` | Bù hai, IEEE 754, nhân bằng phần cứng, bộ cộng, máy trạng thái, LC-3, hợp ngữ, MIPS, hiệu năng, Amdahl, đường ống, dự đoán rẽ nhánh, cache, bộ nhớ ảo, RAID | Ví dụ in trong PH và PP |
| Hacking · Linux, mạng và bảo mật (32) | `hacking.py` | Kế hoạch kiểm thử có phép, lệnh Linux (grep/cut/sort/uniq), path traversal, quyền rwx & umask, tiến trình & tín hiệu kill, biến Bash, soát passwd/shadow, mạng con IP, bắt tay TCP, header IP, quét cổng, ARP spoofing, tường lửa, băm mật khẩu & từ điển, độ mạnh mật khẩu, WEP dùng lại IV, RSA & mã hoá lai, chống phát lại, SQL injection, URL lừa đảo, dò mật khẩu từ log, toàn vẹn tệp (rpm -V), SELinux, leo thang đặc quyền, beacon mã độc, tiến trình ẩn; mạng không dây: phát hiện deauth, lỗ hổng PIN WPS, dò từ điển bắt tay WPA2, giả mạo DNS, XSS, tiêm lệnh hệ thống — **toàn bộ mô phỏng trong bộ nhớ, không tác động mạng/hệ thống thật** | Black Hat Python 2e (BH), Linux Bible 11e (LB), Hacking: Beginner to Expert Guide (HK) |
| Hacking · Tấn công và phòng thủ theo CEH (21) | `hacking_ceh.py` | Chuỗi tấn công 7 giai đoạn, lần vết email, đoán hệ điều hành qua TTL, nhận ra kiểu quét cổng, chuyển vùng DNS, CVSS, bảng cầu vồng, tràn bộ đệm & canary, giấu tin trong ảnh, luật YARA, tràn bảng CAM & port security, SYN flood & SYN cookie, phân mảnh gói tin & IDS, mã phiên đoán được, SSRF, SQL injection mù, quyền ứng dụng điện thoại, Modbus, IAM trên đám mây, ECB & CBC, Diffie–Hellman — **toàn bộ mô phỏng trong bộ nhớ** | Certified Ethical Hacker v13 (EH) |
| Hacking · Rủi ro và chuẩn mới 2025–2026 (8) | `hacking_moi.py` | Lỗi thì đóng hay mở, soát gói thư viện, lệnh giấu lừa trợ lý AI, quyền của tác tử AI, passkey, luật mật khẩu NIST, OAuth và PKCE, chuyển sang mật mã hậu lượng tử | OWASP Top 10:2025, OWASP Agentic 2026, NIST SP 800-63B-4, RFC 9700, NIST IR 8547; PKCE khớp ví dụ trong RFC 7636 |
| Vi mạch: mạch số và Verilog (38), op-amp (22), CMOS tương tự và dao động (20), transistor lưỡng cực (8), tần số, hồi tiếp và nhiễu (12), linh kiện thật (7) | `mach_ic/` | Cổng logic, Karnaugh, chốt, flip-flop, máy trạng thái; khuếch đại, lọc, 555, ổn áp; transistor MOS, tầng khuếch đại, cặp vi sai, ổn định, bandgap; mức điện áp, định thời, SRAM/DRAM, FPGA, ADC; tầng lưỡng cực, nguồn Widlar, lớp B; dao động, PLL, tụ chuyển mạch; Verilog, LFSR, TTL; f_T, Nyquist, nhiễu 1/f; op-amp ống lồng, cascode gập, hai tầng, hồi tiếp đồng pha; vùng dưới ngưỡng, bão hoà vận tốc, latch-up | Ví dụ in trong RL, FR, RZ, GR, WK và FL |

Ghi chú khi đối chiếu sách:

- **300 bài, bài 8**: nghiệm in trong sách (−6,74456 và 4,74456) sai; đúng là −1,6861 và 1,1861. **Bài 86**: ví dụ in ra chưa xếp cột theo tổng.
- **LP** dùng Python 2 (`1/4` bằng 0, `raw_input`, `print` không ngoặc); bài học dùng Python 3 và ghi chú chỗ khác.
- **AN 18.2 (máy bán vé)**: mã giả viết `while D > c`, sai khi D đúng bằng mệnh giá (ví dụ D = 20 sẽ không trả đồng 20); bản cài đặt dùng `≥`.
- **AN 53 (phủ đỉnh)**: mã giả của sách thường **không** cho ra một phủ đỉnh; trang thuật toán so sánh nó với xấp xỉ tỉ số 2, tham lam theo bậc và nghiệm tối ưu vét cạn.

- **EH (bảng cầu vồng, CBC, CVSS)**: sách mô tả bảng cầu vồng như bảng tra thẳng và nói lỗi CBC lan ra mọi khối sau; bài học dạy đúng là chuỗi băm–rút gọn và lỗi chỉ hỏng hai khối. Sách dùng CVSS 4.0, bài học dùng công thức 3.1.

---

## 🛠️ Công nghệ sử dụng

| Thành phần | Công nghệ |
| ------------ | ----------- |
| **Backend** | Python 3.11, Flask, SQLite3 |
| **Caching** | Redis (Upstash Cloud), Flask-Caching |
| **Frontend** | HTML5, Tailwind CSS v4 (Tailwind CLI), JavaScript thuần (mô hình 2D bằng SVG), chế độ sáng/tối |
| **Database** | PostgreSQL (tài khoản, khi có `DATABASE_URL`) hoặc SQLite; SQLite khi chạy trên máy |
| **Testing** | Pytest, GitHub Actions |
| **Deployment** | Docker, Docker Compose, nginx, gunicorn, Render |
| **Mô phỏng** | `sys.settrace` của Python, không cần thư viện ngoài |

---

## 📂 Cấu trúc thư mục

```text
chinh_hop_app/
├── .github/workflows/          # CI: chạy pytest khi đẩy lên main
├── assets/
│   └── tailwind.css            # Nguồn Tailwind CSS v4 (bảng màu @theme, các lớp @apply)
├── static/
│   ├── css/app.css             # CSS đã biên dịch & nén (npm run build:css) — được commit
│   ├── icon.svg, icon.png      # Biểu tượng trên tab trình duyệt và màn hình chính điện thoại
│   ├── fonts/                  # Phông VT323, Inter, Geist Mono (kèm giấy phép OFL)
│   └── js/
│       ├── theme.js            # Bật/tắt chế độ tối
│       ├── chay_python.js      # Chạy mã Python của người học trong Web Worker (Pyodide)
│       ├── chay_c.js           # Dịch và chạy C/C++ của người học trong Web Worker (Clang WebAssembly)
│       ├── chay_rust.js        # Gửi mã Rust tới Rust Playground để dịch và chạy
│       ├── may_arm.js, stm32f1.js, chay_firmware.js  # Giả lập Cortex-M3 và STM32F103, chạy tệp .hex/.elf/.bin
│       ├── to_mau.js           # Tô màu mã trong ô soạn
│       ├── cham_bai.js         # So output, chấm bài tập, lịch sử chấm
│       ├── chon.js             # Ô chọn tự vẽ thay cho <select>
│       ├── tien_trinh.js       # Lưu tiến trình học trong trình duyệt
│       ├── mach.js, mach_ve.js, mach_bai.js  # Tính mạch điện, vẽ linh kiện, mạch của 136 bài
│       ├── bo_mach.js, chay_mach.js, ma_mach.js  # Số liệu các bo, chạy mã trên mạch, khung soạn mã
│       ├── linh_kien.js, may_do.js, mach_mau.js  # Linh kiện số, dao động ký và virtual terminal, mạch mẫu
│       └── mo_hinh.js          # Vẽ mô hình 2D của bước đang mô phỏng
├── templates/
│   ├── _dau_html.html          # <head> dùng chung
│   ├── _dau_trang.html         # Thanh điều hướng dùng chung
│   ├── _hinh8.html             # Hình 8×8 của từng môn
│   ├── _danh_muc.html          # Danh mục thuật toán dùng chung (thanh bên)
│   ├── index.html              # Trang giới thiệu (landing page)
│   ├── bai_tap.html, bai_tap_chi_tiet.html  # Danh sách bài tập, trang làm bài
│   ├── ctf.html, ctf_chi_tiet.html  # Danh sách CTF, trang làm CTF
│   ├── cai_dat.html, tai_lieu.html  # Cài đặt môi trường, tài liệu tham khảo
│   ├── tai_khoan.html          # Đăng ký, đăng nhập, quên và đặt lại mật khẩu
│   ├── hoi_dap.html, chu_de.html, xep_hang.html, quan_tri.html  # Hỏi đáp, xếp hạng, quản trị
│   └── thuat_toan.html         # Trang bài học (mô phỏng, kiểm tra, luyện tập)
├── huong_dan.py                # Nội dung trang Cài đặt và Tài liệu tham khảo
├── mon.py                      # Sáu môn: IT, An ninh mạng, Electrical Engineering, Lập trình nhúng, TinyML, Kỹ sư AI
├── mach_ic/                    # 136 bài mạch điện, 134 bài tập tính mạch
├── tieng_anh_ky_su.py          # 12 bài tiếng Anh cho kĩ sư
├── bai_doc/                    # 371 bài đọc: *.txt, mạch kèm bài (mach.txt), nguồn (nguon.py)
├── firmware/                   # Mã Rust, cấu hình và script dịch lại các firmware mẫu
├── static/firmware/            # Firmware mẫu đã dịch (.hex) kèm mã nguồn
├── thuat_toan/                 # Gói 290 bài học
│   ├── __init__.py             # Gộp danh mục các chương, chay_thuat_toan()
│   ├── bai_giang.py            # Ý tưởng, độ phức tạp, điểm cần nhớ của từng bài; trích mã nguồn
│   ├── ma_gia.py               # Mã giả của từng bài
│   ├── mo_phong.py             # Mô phỏng từng dòng mã đang chạy và giá trị biến
│   ├── hinh.py                 # Dữ liệu hình 2D của các biến cho mô phỏng
│   ├── ma_khac/                # Bản C++ và Rust: <khoá>.cpp, <khoá>.rs; phần lập trình: .c, .cpp, .py
│   ├── bai_tap_ai.py           # 44 bài tập kỹ sư AI
│   ├── bai_tap_prompt.py       # 18 bài tập prompt engineering
│   ├── bai_tap_devops.py       # 28 bài tập DevOps
│   ├── bai_tap_harness.py      # 14 bài tập harness engineering
│   ├── bai_tap_an_ninh.py      # 23 bài tập kỹ sư an ninh mạng
│   ├── bai_tap_rust.py         # 34 bài tập Rust
│   ├── bai_tap_rs/             # Lời giải Rust của mọi bài viết mã; .dau.rs là mã mở đầu
│   ├── buoc/                   # Các bước chạy đã ghi của bản C, C++, Rust
│   ├── dich.py                 # Dịch sang tiếng Anh theo từ điển
│   ├── tieng_anh.json          # Từ điển Việt – Anh
│   ├── cau_hoi.py              # Tạo câu hỏi luyện tập ngẫu nhiên cho từng bài
│   ├── kiem_tra.py             # Kiểm tra tính đúng: đối chiếu với vét cạn / thư viện chuẩn
│   ├── _chung.py               # Đọc & kiểm tra tham số từ web
│   ├── bai_tap.py              # 137 bài tập nhập môn: đề, lời giải mẫu, bộ sinh test
│   ├── bai_tap_tt.py           # 70 bài theo từng thuật toán, 6 bài vá lỗ hổng
│   ├── bai_tap_it.py           # 41 bài SQL, Git, Docker, hệ điều hành
│   ├── bai_tap_nc.py           # 45 bài cho người mới, khoa học máy tính, an ninh mạng
│   ├── bai_tap_nhung.py        # 33 bài nhúng, mỗi bài có lời giải Python và C
│   ├── ctf.py                  # 21 thử thách CTF giả lập trong bộ nhớ
│   ├── lo_trinh.py             # 19 lộ trình học, bài nên học trước
│   ├── ch0_python.py, ch0_nhap_mon.py  # Nhập môn Python và C
│   ├── ch0_python_nc.py, ch0_cpp.py    # Python nâng cao và C++ hiện đại
│   ├── kien_truc.py            # Kiến trúc máy tính
│   ├── ch1_co_ban.py … ch7_cay.py
│   ├── an_bo_sung.py           # Phần bổ sung từ Algorithms Notes
│   ├── hacking.py              # Hacking: Linux, mạng và bảo mật (mô phỏng)
│   ├── hacking_ceh.py          # Hacking: tấn công và phòng thủ theo CEH v13 (mô phỏng)
│   └── hacking_moi.py          # Hacking: rủi ro và chuẩn bảo mật 2025–2026 (mô phỏng)
├── cong_cu/ghi_buoc.py         # Ghi các bước chạy của bản C, C++, Rust bằng gdb
├── tests/
│   ├── test_logic.py           # Phần chỉnh hợp (logic.py)
│   ├── test_ch1_co_ban.py … test_ch7_cay.py, test_an_bo_sung.py
│   ├── test_ma_khac.py         # Chạy bản C++, Rust, C và chương trình Python đầy đủ
│   ├── test_bai_tap.py         # Bài tập: ví dụ, lời giải độc lập, trang, bộ so output
│   ├── test_bai_tap_nc.py      # 78 bài mới: đối chiếu độc lập, dịch lời giải C bằng gcc
│   ├── test_bai_tap_rust.py    # Mọi lời giải Rust dịch được, đúng output (cần rustc)
│   ├── test_firmware.py        # Lõi Cortex-M3, ngoại vi STM32F103, các firmware mẫu
│   ├── test_linh_kien.py       # Linh kiện số, dao động ký, virtual terminal
│   ├── test_bai_tap_tt.py, test_ctf.py  # Bài theo thuật toán (đối chiếu vét cạn), CTF và bài vá
│   ├── test_tieng_anh_va_hinh.py  # Bản tiếng Anh và dữ liệu mô hình 2D
│   ├── test_trang_chinh.py     # Trang chủ và bài chỉnh hợp
│   ├── test_tien_trinh.py      # Lưu tiến trình học (cần Node.js)
│   ├── test_tai_khoan.py       # Đăng ký, đăng nhập, đặt lại mật khẩu, đồng bộ
│   ├── test_xoa_tai_khoan.py   # Tự xoá, báo trước rồi dọn tài khoản bỏ không
│   ├── test_ghi_buoc.py        # Bước đã ghi khớp với mã C, C++, Rust
│   ├── test_mach_ic.py, mach_ic.js  # Mạch điện khớp công thức và ví dụ trong sách (cần Node.js)
│   ├── test_tieng_anh_ky_su.py # Bài tiếng Anh cho kĩ sư
│   ├── test_cong_dong.py       # Xác minh email, hỏi đáp, xếp hạng, sao lưu, ghi lỗi
│   ├── test_lo_trinh_va_viec_nho.py  # Lộ trình, báo lỗi, riêng tư, sitemap
│   ├── test_lich_hoc.py        # Lịch học, xác nhận và email nhắc
│   ├── test_chiu_tai.py        # Trần CPU/RAM, hàng đợi, giới hạn theo IP, SQL injection, XSS
│   └── test_danh_muc.py        # Mọi bài: chạy được, mô phỏng, câu hỏi, kiểm tra, trang & API
├── .env                        # Tự tạo khi cần: các biến môi trường ở Bước 2 (Không push lên Git)
├── app.py                      # Flask server & APIs
├── tai_khoan.py                # Tài khoản, tiến trình học trên máy chủ, email đặt lại mật khẩu
├── cong_dong.py                # Tên hiển thị, bảng xếp hạng CTF, hỏi đáp
├── van_hanh.py                 # Ghi lỗi máy chủ, sao lưu và khôi phục dữ liệu
├── lich_hoc.py                 # Lịch học hằng tuần, luồng nền gửi email nhắc
├── tinh_toan.py                # Chạy phần nặng trong tiến trình con, giới hạn theo IP
├── gunicorn.conf.py            # Số luồng, thời gian chờ (gunicorn tự đọc)
├── nginx.conf                  # Cửa trước của bản Docker
├── logic.py                    # Thuật toán chỉnh hợp của đồ án gốc
├── benchmark.py                # Đo hiệu năng phần chỉnh hợp và test biên (assert)
├── DESIGN.md                   # Quy tắc thiết kế giao diện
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

### Bước 2 (tuỳ chọn): Cấu hình biến môi trường (Redis)

Tạo một file `.env` nằm ở thư mục gốc (ngang hàng với `app.py`) với nội dung:

```env
# Dùng link Upstash Cloud (Bắt buộc dùng rediss:// để bảo mật TLS)
REDIS_URL="rediss://default:mat_khau_cua_ban@singapore-xxx.upstash.io:6379"
```

Phần tài khoản không cần cấu hình khi chạy trên máy: dữ liệu nằm trong `history.db`, liên kết đặt lại mật khẩu in ra cửa sổ dòng lệnh. Đặt thêm `SECRET_KEY` nếu không muốn phải đăng nhập lại mỗi lần khởi động.

*(Nếu không có Redis, hệ thống sẽ tự động chạy bằng RAM nội bộ `SimpleCache`).*

### Bước 3: Chạy chương trình

```bash
python app.py
```

Truy cập giao diện tại: **<http://localhost:5000>** (danh sách bài học: **<http://localhost:5000/thuat-toan>**).

Hoặc chạy bằng Docker:

```bash
docker compose up -d --build
```

Sau khi sửa mã Python hoặc `templates/`, chạy `docker compose restart` để web nhận thay đổi.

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

**1. Chạy toàn bộ kiểm thử (290 bài học có mã, 136 bài mạch điện, 493 bài tập viết mã, 134 bài tập mạch, 21 CTF, đối chiếu số liệu giáo trình):**

```bash
python -m pytest tests/ -q
```

*(Phần C, C++ và Rust cần `gcc`, `g++` và `rustc`; máy không có thì các ca đó được bỏ qua.)*

**Chạy riêng một phần (ví dụ Chương 6):**

```bash
python -m pytest tests/test_ch6_do_thi.py -v
```

**2. Chạy đo đạc hiệu năng phần chỉnh hợp (Benchmark & Assert biên):**

```bash
python benchmark.py
```

---

## 🌐 RESTful API

### 1. Danh sách và chạy bài học

- `GET /api/algorithms`: danh sách bài học và tham số.
- `GET /api/algorithms/<khoa>?<tham số>`: chạy một thuật toán (Có Cache). Trả về tối đa 500 dòng, số dòng thật nằm ở `so_dong`. Ví dụ `/api/algorithms/hau?n=8`, `/api/algorithms/dijkstra`, `/api/algorithms/tim_xau?van_ban=abcabd&mau=abd`.

### 2. Mô phỏng từng dòng

`GET /api/algorithms/<khoa>/trace?<tham số>`

- Trả về các bước chạy kèm những biến mới hoặc vừa đổi ở mỗi bước, tối đa 1000 bước (`truncated` là `true` nếu bị cắt). Thêm `ham=<tên hàm>` để chỉ theo dõi từ khi hàm đó được gọi. Thêm `nn=c`, `nn=cpp` hoặc `nn=rs` để lấy bước đã ghi của bản C, C++, Rust.
- `draw` ở mỗi bước là phần hình 2D vừa đổi, `index` cho biết biến nào là chỉ số của mảng nào.

### 3. Luyện tập và kiểm tra tính đúng

- `GET /api/algorithms/<khoa>/quiz`: một câu hỏi trắc nghiệm ngẫu nhiên của bài, kèm đáp án và lời giải.
- `GET /api/algorithms/<khoa>/verify`: kiểm tra tính đúng của một thuật toán.
- Cả hai nhận `?seed=<số>` để lặp lại đúng câu hỏi hoặc bộ dữ liệu cũ.

Các API ở mục 1–3 nhận thêm `lang=en` để trả về tiếng Anh (mặc định tiếng Việt).

Với các API ở mục 1–3, khoá không tồn tại trả về `404`, tham số sai hoặc dữ liệu quá nặng trả về `400`, gửi quá nhiều trả về `429`, máy chủ bận trả về `503`.

---

## ⚠️ Giới hạn & Lưu ý kỹ thuật

- **Giới hạn dữ liệu nhập**: Mỗi bài tự giới hạn kích thước dữ liệu; phép tính quá 3 giây CPU bị dừng.
- **Tấn công DDoS lớn**: Ứng dụng chặn được một số ít IP gửi dồn dập. Tấn công từ hàng nghìn IP phải chặn ở tầng mạng (Cloudflare, nhà cung cấp máy chủ).
- **Chỉnh giới hạn**: Biến môi trường `SO_TIEN_TRINH`, `HAN_CPU`, `RAM_MB`. Chạy sau proxy khác thì đặt `IP_HEADER` là tiêu đề mà proxy ghi địa chỉ khách.
- **Mô phỏng tối đa 1000 bước**: Bài chạy dài (n quân hậu, TSP, Sudoku) chỉ ghi phần đầu. Hãy nhập dữ liệu nhỏ hơn hoặc chọn hàm ở ô "Theo dõi từ".
- **Mô phỏng C, C++, Rust được ghi sẵn**: Sửa một tệp trong `ma_khac/` thì chạy lại `python cong_cu/ghi_buoc.py` (cần gdb, gcc, g++, rustc), nếu không kiểm thử sẽ báo lỗi. Chỉ theo dõi luồng chính.
- **C++ trong trình duyệt**: Không dùng được `throw` và `try/catch`.
- **Thêm nội dung mới**: Câu tiếng Việt mới cần thêm bản dịch vào `thuat_toan/tieng_anh.json`, nếu không trang tiếng Anh sẽ hiện nguyên tiếng Việt.
- **Bài đa luồng**: Mô phỏng chỉ thấy phần mã chạy ở luồng chính.
- **Tiến trình học thử**: Chỉ có trên trình duyệt đang dùng; đổi máy hoặc xoá dữ liệu trang web là mất. Đăng nhập thì không mất.
- **Sao lưu tự động qua email không có mật khẩu**: Khôi phục từ bản đó thì mọi người phải đặt lại mật khẩu qua email. Bản tải tay ở `/quan-tri` có đủ.
- **Máy chủ Render**: Tự động "ngủ đông" (Spin down) nếu không có truy cập trong 15 phút, sử dụng **UptimeRobot** để ping giữ web luôn "thức". Email nhắc lịch học chỉ gửi được khi web thức; trễ quá giờ học 30 phút thì bỏ buổi đó.

---

## 🚢 Triển khai Online (Live Demo)

👉 **<https://dsa-ffa.onrender.com/>**

### Bật tài khoản trên Render miễn phí

Render miễn phí xoá ổ đĩa mỗi lần web ngủ và chặn cổng SMTP, nên tài khoản nằm ở PostgreSQL bên ngoài và email gửi qua API HTTPS. Thiếu `DATABASE_URL` hoặc `SECRET_KEY` thì web vẫn chạy, chỉ ẩn phần đăng ký / đăng nhập.

1. Tạo cơ sở dữ liệu miễn phí ở [Neon](https://neon.com), chọn vùng gần máy chủ Render nhất, chép chuỗi kết nối loại **pooled**. Không dùng Postgres miễn phí của Render vì bị xoá sau 30 ngày.
2. Tạo tài khoản [Brevo](https://www.brevo.com) (miễn phí 300 email/ngày), xác minh địa chỉ người gửi, tạo API key.
3. Trên Render, mở web service → **Environment**, thêm:

| Biến | Giá trị |
| --- | --- |
| `DATABASE_URL` | Chuỗi kết nối của Neon |
| `SECRET_KEY` | Chuỗi ngẫu nhiên: `python -c "import secrets; print(secrets.token_hex(32))"` |
| `BREVO_API_KEY` | API key của Brevo |
| `EMAIL_GUI` | Địa chỉ người gửi đã xác minh ở Brevo |
| `QUAN_TRI` | Email tài khoản của người quản trị (đã xác minh trên web), mở được `/quan-tri` và nhận email báo lỗi |

### Sao lưu và khôi phục

Mỗi tuần web gửi một bản sao lưu tới email `QUAN_TRI` (cần cấu hình Brevo). Tệp `.zip` đính kèm có email và tiến trình học, không có mật khẩu; giải nén ra tệp `.jsonl` để khôi phục.

Muốn có bản đầy đủ thì tải tệp `.jsonl` ở `/quan-tri`. Tệp có email và mật khẩu đã băm của mọi người dùng, đừng để ở nơi công khai. Khôi phục vào một cơ sở dữ liệu trống:

```bash
DATABASE_URL="postgresql://..." python van_hanh.py khoi-phuc tep.jsonl
```

Thiếu `BREVO_API_KEY` hoặc `EMAIL_GUI` thì vẫn đặt được lịch nhưng không có email nhắc. Bảng dữ liệu tự tạo ở lần dùng đầu tiên. 

### Đổi tên miền

Phần `chinh-hop-app` trong địa chỉ `onrender.com` cố định từ lúc tạo service. Có hai cách:

1. **Tạo service mới** trên Render với tên mong muốn, nối cùng kho GitHub và chép toàn bộ biến môi trường. Web mới chạy ổn thì đặt `DIA_CHI_WEB` ở service cũ là địa chỉ mới để liên kết cũ tự chuyển sang, vài tuần sau xoá service cũ.
2. **Gắn tên miền riêng**: mua tên miền, vào service → **Settings → Custom Domains → Add Custom Domain**, thêm bản ghi DNS theo hướng dẫn rồi bấm **Verify**.

Mở được địa chỉ mới rồi mới đặt `DIA_CHI_WEB` là địa chỉ đó (từ lúc này địa chỉ `onrender.com` tự chuyển sang) và sửa các liên kết trong tệp này. Triển khai ngoài Render cũng đặt `DIA_CHI_WEB` (ví dụ `https://ten-mien.vn`) để email có liên kết đúng.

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
