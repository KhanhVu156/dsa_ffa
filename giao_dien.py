"""Chữ của giao diện chung (đầu trang, tìm kiếm, công cụ) kèm bản tiếng Anh, và các chương trình mẫu của trang Trình biên dịch, Xem thuật toán chạy."""
from thuat_toan.dich import dich, them_nhieu

them_nhieu(
    ("Học lập trình từ con số 0, thuật toán, an ninh mạng, mạch điện, lập trình nhúng, TinyML và kỹ sư AI miễn phí, có mã chạy ngay và mô phỏng trên trang.", "Learn programming from zero, algorithms, cybersecurity, circuits, embedded programming, TinyML and AI engineering for free, with code and simulations that run on the page."),
    ("Nền tảng, phỏng vấn, lập trình nhúng, TinyML và kỹ sư AI", "Foundations, interviews, embedded programming, TinyML and AI engineering"), ("nguồn kiểm chứng", "sources to check against"),
    ("Các tài liệu dưới đây cho biết cần dạy những gì. Lời giảng được viết lại, chỗ sai hoặc đã cũ được sửa theo tài liệu chính thức. Nguồn để kiểm chứng nằm cuối từng bài.",
     "The works below decided what to cover. The explanations are our own, and wrong or outdated points were corrected against official documentation. Sources to check are at the end of each lesson."),
    ("John Washam · giấy phép CC BY-SA 4.0", "John Washam · CC BY-SA 4.0 licence"), ("Các bài viết về điện tử và lập trình nhúng", "Articles on electronics and embedded programming"),
    ("Bộ câu hỏi phỏng vấn kĩ sư nhúng", "Interview questions for embedded engineers"), ("Markus Nagel và cộng sự · Qualcomm AI Research", "Markus Nagel et al. · Qualcomm AI Research"),
    # đầu trang
    ("Môn học", "Subjects"), ("Công cụ", "Tools"), ("Tra cứu", "Reference"), ("Menu", "Menu"),
    ("Lập trình, thuật toán, SQL, Git, Docker, hệ điều hành", "Programming, algorithms, SQL, Git, Docker, operating systems"),
    ("Linux, mạng, mật mã, lỗ hổng web", "Linux, networks, cryptography, web flaws"), ("Mạch điện, mạch số, op-amp, vi mạch", "Circuits, digital logic, op amps, ICs"),
    ("Từ vựng và bài đọc cho kĩ sư", "Vocabulary and readings for engineers"), ("Viết mã, máy chấm ngay", "Write code, graded at once"), ("Bài tập mạch điện", "Circuit exercises"),
    ("Mỗi lần mở là một bộ số mới", "New numbers every time you open one"), ("Trình biên dịch", "Compiler"), ("Python, C, C++, Rust và SQL ngay trên trình duyệt", "Python, C, C++, Rust and SQL in your browser"),
    ("Xem thuật toán chạy", "Algorithm visualizer"), ("Dán mã Python, xem từng bước", "Paste Python code, watch every step"), ("Dựng mạch điện", "Circuit builder"),
    ("Đặt linh kiện, nối dây, đo thử", "Place parts, wire them, measure"), ("Chọn bài khác", "Other lessons"),
    # trang chủ, trang môn và lộ trình
    ("Bấm vào từng nhóm để xem các bài.", "Open a group to see its lessons."), ("Mở công cụ là dùng được ngay", "Tools ready to use"), ("Tự làm rồi biết đúng sai ngay", "Practice with instant feedback"),
    ("Mọi thứ chạy trong trình duyệt của bạn, không cần cài gì và không cần tài khoản.", "Everything runs in your browser, with nothing to install and no account."),
    ("Viết và chạy Python, C, C++, Rust và SQL.", "Write and run Python, C, C++, Rust and SQL."),
    ("Dán mã Python của bạn, xem từng dòng chạy và dữ liệu đổi thành hình.", "Paste your Python code, watch each line run and see the data as pictures."),
    ("Đặt linh kiện hoặc bo Arduino, STM32, ESP32, nối dây, viết mã rồi xem mạch chạy.", "Place parts or an Arduino, STM32 or ESP32 board, wire them, write code and watch the circuit run."),
    ("bài tập có bộ test ngẫu nhiên, chấm ngay trên trang.", "exercises with random tests, graded on the page."),
    ("bài tính mạch, mỗi lần mở là một bộ số mới.", "circuit problems, with new numbers every time."),
    ("thử thách tìm cờ rồi vá lỗ hổng trên ứng dụng giả lập.", "challenges: find the flag, then patch the flaw in a simulated app."),
    ("Đọc một đoạn ngắn, học khoảng 20 thuật ngữ rồi kiểm tra.", "Read a short passage, learn about 20 terms, then take a test."),
    ("Công cụ của lập trình viên", "Developer tools"), ("Đã viết được chương trình nhỏ, muốn dùng thành thạo SQL, Git, Docker và hiểu hệ điều hành bên dưới.", "You can write small programs and want to master SQL, Git and Docker and understand the operating system underneath."),
    ("Hỏi dữ liệu bằng SQL", "Query data with SQL"), ("SQL nâng cao và chỉ mục", "Advanced SQL and indexes"), ("Git mỗi ngày", "Everyday Git"), ("Tiến trình, CPU và bộ nhớ", "Processes, CPU and memory"),
    ("Chạy song song an toàn", "Safe concurrency"), ("Đóng gói bằng Docker", "Packaging with Docker"),
    ("Chưa học mạch điện bao giờ. Đi từ định luật Ohm tới bộ nguồn chỉnh lưu và transistor đóng cắt.", "You have never studied circuits. Go from Ohm's law to rectifier supplies and switching transistors."),
    ("Điện áp, dòng điện, điện trở", "Voltage, current, resistance"), ("Giải mạch có nhiều nhánh", "Solving circuits with several branches"), ("Mạch tương đương và đo đạc", "Equivalent circuits and measurement"),
    ("Tụ điện và cuộn cảm", "Capacitors and inductors"), ("Dòng xoay chiều", "Alternating current"), ("Diode và transistor", "Diodes and transistors"),
    # bài đọc
    ("Chưa từng lập trình. Đi từ câu hỏi máy tính là gì, qua biến, vòng lặp, hàm, tới dự án nhỏ và những thuật toán đầu tiên.", "Never programmed before. Start from what a computer is, then variables, loops and functions, a small project and your first algorithms."),
    ("Xem Python chạy từng bước", "Watch Python run step by step"), ("Cách học và cách giải", "How to study and solve"), ("Kiến thức hệ thống hay bị hỏi", "Systems knowledge often asked"),
    ("Thiết kế hệ thống lớn", "Designing large systems"), ("Hồ sơ và buổi phỏng vấn", "CV and interview day"),
    # mô hình 2D các bộ phận máy tính
    ("Bên trong máy tính", "Inside a computer"), ("Mô hình 2D chạy từng bước của bo mạch chủ, CPU, ALU, RAM, cache, đường ống lệnh, ổ đĩa, ngắt và DMA.", "Step-by-step 2D models of the motherboard, CPU, ALU, RAM, cache, instruction pipeline, disks, interrupts and DMA."),
    ("Chọn một bộ phận, bấm Chạy và xem dữ liệu đi tới đâu. Mỗi mô hình đổi được dữ liệu và đi từng bước.", "Choose a part, press Play and watch where the data goes. You can change the data of every model and go step by step."),
    ("Bộ phận", "Part"), ("Học sâu hơn", "Learn more"), ("Mô hình 2D của bộ phận", "2D model of the part"), ("Mô hình bộ phận", "Part model"), ("Xem các bộ phận khác", "See the other parts"),
    ("CPU, RAM, cache, ổ đĩa chạy từng bước", "CPU, RAM, cache and disks, step by step"), ("Xem CPU, RAM, cache, ổ đĩa và bo mạch chủ làm việc từng bước.", "Watch the CPU, RAM, cache, disks and motherboard work step by step."),
    # bản đồ kiến thức
    ("Bản đồ kiến thức", "Knowledge map"), ("Toàn bộ bài học trên một hình", "Every lesson in one picture"), ("Mở toàn bộ", "Expand all"), ("Thu gọn", "Collapse all"),
    ("Bấm vào một nhánh để mở ra. Trong mỗi nhánh, bài đứng trước nên học trước. Kéo để di chuyển.", "Click a branch to open it. Inside a branch, earlier items come first. Drag to move around."),
    ("Toàn bộ kiến thức của trang trên một sơ đồ nhánh: môn, nhóm, chương và từng bài.", "Everything on this site as one branching diagram: subjects, groups, chapters and lessons."),
    ("Nên bắt đầu từ đâu?", "Where should I start?"), ("Chưa biết gì về lập trình", "Never programmed"), ("Thích mạch điện và thiết bị", "Interested in circuits and devices"), ("Muốn đi làm lập trình viên", "Want a programming job"), ("Muốn làm bảo mật", "Want to work in security"),
    ("Bắt đầu từ con số 0", "Start from zero"), ("C, thanh ghi, RTOS, bootloader, Linux nhúng", "C, registers, RTOS, bootloaders, embedded Linux"), ("Mạng nơ-ron trên vi điều khiển", "Neural networks on microcontrollers"),
    ("Mỗi bài có một mạch kèm mã Arduino chạy ngay trên trang. Muốn tự dựng mạch thì mở khung dựng mạch; muốn viết C và được chấm thì làm bài tập lập trình.",
     "Every lesson has a circuit with Arduino code that runs on the page. To design your own, open the circuit builder; to write C and have it graded, do the programming exercises."),
    ("Mỗi bài gắn với một bài học, có mức khó và gợi ý từng bước. Bài nhúng có thêm lời giải mẫu bằng C.", "Every exercise belongs to a lesson, with a difficulty level and step-by-step hints. Embedded exercises also have a sample solution in C."),
    ("Các nhóm bài tập", "Exercise groups"), ("Xem lời giải mẫu bằng C", "Show the sample solution in C"),
    ("Mã Python và C trong bài sửa và chạy được ngay. Muốn viết từ trang trắng thì mở trình biên dịch.", "The Python and C code in the lessons can be edited and run at once. To write from scratch, open the compiler."),
    ("Bắt đầu từ bài đầu tiên", "Start with lesson one"),
    ("Kiểm tra nhanh", "Quick check"), ("Học tiếp", "Go further"), ("Nguồn để kiểm chứng", "Sources to check"), ("Trả lại mã gốc", "Restore the original code"), ("Đúng.", "Correct."), ("Chưa đúng, thử lại.", "Not quite, try again."),
    ("Mã của bạn", "Your code"), ("Đang chờ khối mã trước…", "Waiting for the previous code block…"), ("Hay nhầm", "Common mistake"),
    ("Trình duyệt này không có giọng đọc tiếng Anh. Hãy thử Chrome hoặc Edge.", "This browser has no English voice. Try Chrome or Edge."),
    ("Mô phỏng mạch", "Circuit simulation"), ("Mở mạch và mã", "Open the circuit and code"),
    ("Mạch này sửa được: kéo linh kiện, đổi mã rồi chạy lại. Bản gốc trong bài không bị thay đổi.", "You can edit this circuit: move parts, change the code and run it again. The original in the lesson stays unchanged."),
    ("Đã biết cơ bản về lập trình. Đi từ một chiếc LED tới RTOS, bootloader và Linux nhúng.", "You know basic programming. Go from one LED to an RTOS, a bootloader and embedded Linux."),
    ("Bắt đầu và điện tử", "First steps and electronics"), ("C cho nhúng", "C for embedded"), ("Vi điều khiển và ngoại vi", "Microcontrollers and peripherals"), ("Cảm biến và giao tiếp", "Sensors and communication"),
    ("Dựng, nạp và gỡ lỗi", "Build, flash and debug"), ("RTOS và sản phẩm thật", "RTOS and real products"),
    ("Đã biết Python và một chút C. Đưa một mạng nơ-ron từ máy tính xuống vi điều khiển.", "You know Python and a little C. Take a neural network from a computer down to a microcontroller."),
    ("LLM, RAG, tác tử, tinh chỉnh, vận hành", "LLMs, RAG, agents, fine-tuning, operations"),
    ("Mỗi chủ đề có bài tập viết mã với bộ test ngẫu nhiên: tự cài attention, BPE, BM25, vòng lặp tác tử, KV cache, bộ chấm và bộ chặn thông tin nhạy cảm.", "Every topic has coding exercises with random tests: build attention, BPE, BM25, an agent loop, a KV cache, graders and a filter for sensitive data yourself."),
    ("Đã viết được Python. Đi từ cách mô hình sinh chữ tới một ứng dụng AI có đánh giá, an toàn và chạy được lâu dài.", "You can write Python. Go from how a model generates text to an AI application with evals, safety and a long life in production."),
    ("Hiểu mô hình ngôn ngữ", "Understand language models"), ("Điều khiển đầu ra", "Control the output"), ("Tìm đúng tài liệu", "Find the right documents"), ("Công cụ và tác tử", "Tools and agents"),
    ("Đánh giá và an toàn", "Evals and safety"), ("Phục vụ nhanh và rẻ", "Fast and cheap serving"), ("Huấn luyện và nén", "Train and compress"), ("Dự án cuối", "Capstone"),
    ("Kỹ sư DevOps", "DevOps engineer"),
    ("Biết một chút lập trình. Đi đúng thứ tự: Linux trước Docker, mạng trước Kubernetes, Git trước CI/CD, đọc log trước công cụ giám sát.", "You know a little programming. Learn in the right order: Linux before Docker, networking before Kubernetes, Git before CI/CD, reading logs before monitoring tools."),
    ("Linux, Bash và SSH", "Linux, Bash and SSH"), ("Mạng và TCP/IP", "Networking and TCP/IP"), ("Git, CI/CD và YAML", "Git, CI/CD and YAML"), ("Tự động hoá máy chủ và hạ tầng", "Automate servers and infrastructure"),
    ("Kubernetes, Helm và GitOps", "Kubernetes, Helm and GitOps"), ("Cân bằng tải, log và giám sát", "Load balancing, logs and monitoring"), ("Tường lửa và bảo mật đám mây", "Firewalls and cloud security"), ("Sự cố và dự án có số đo", "Incidents and a measured project"),
    ("Prompt engineering cho lập trình viên và vi mạch", "Prompt engineering for programmers and chip designers"),
    ("Đã dùng trợ lý AI để viết mã. Học cách giao việc rõ, đo kết quả và bắt lỗi. Lập trình viên và người thiết kế vi mạch có phần riêng sau hai chặng đầu.", "You have used an AI assistant to write code. Learn to hand over work clearly, measure the results and catch mistakes. Programmers and chip designers each get their own part after the first two stages."),
    ("Viết prompt cho đúng", "Write prompts properly"), ("Đo và tối ưu prompt", "Measure and optimise prompts"), ("Giao việc cho trợ lý viết mã", "Hand work to a coding assistant"),
    ("Vi mạch số: từ đặc tả tới định thời", "Digital chips: from spec to timing"), ("Mạch tương tự và bảo mật dữ liệu", "Analog circuits and data protection"), ("Dự án có bằng chứng", "A project with evidence"),
    ("Kỹ sư an ninh mạng", "Cybersecurity engineer"),
    ("Biết một chút lập trình. Đi qua 12 chặng, từ Linux và mạng tới SIEM, đám mây, ứng phó sự cố và bảo vệ hệ thống thật.", "You know a little programming. Go through 12 stages, from Linux and networks to SIEM, the cloud, incident response and protecting real systems."),
    ("1. Linux", "1. Linux"), ("2. Mạng máy tính", "2. Networking"), ("3. Python cho an ninh", "3. Python for security"), ("4. Git và GitHub", "4. Git and GitHub"), ("5. Hệ điều hành", "5. Operating systems"), ("6. Bảo mật web", "6. Web security"),
    ("7. Kiểm thử xâm nhập", "7. Penetration testing"), ("8. SIEM và giám sát", "8. SIEM and monitoring"), ("9. Bảo mật đám mây", "9. Cloud security"), ("10. Ứng phó sự cố", "10. Incident response"), ("11. Tự động hoá bảo mật", "11. Security automation"), ("12. Bảo mật production", "12. Production security"),
    ("Harness engineering", "Harness engineering"),
    ("Đã biết tác tử là gì hoặc đang dùng trợ lý viết mã. Dựng môi trường quanh mô hình để lỗi đã gặp không lặp lại.", "You know what an agent is or already use a coding assistant. Build the environment around the model so that a mistake, once seen, does not return."),
    ("Tác tử và harness", "Agents and the harness"), ("Công cụ và bản đồ", "Tools and the map"), ("Cảm biến và hàng rào", "Sensors and fences"),
    ("Việc dài và người chấm riêng", "Long work and a separate judge"), ("Nhiều tác tử, đo và tháo bớt", "Many agents, measuring and removing parts"), ("Harness của riêng bạn", "Your own harness"),
    ("Hiểu mô hình", "Understand the model"), ("Bốn dự án", "Four projects"), ("Lượng tử hoá", "Quantization"), ("Nhanh hơn, nhỏ hơn", "Faster and smaller"), ("Nhiều thiết bị và quyền riêng tư", "Many devices and privacy"),
    # tìm kiếm
    ("Tìm bài học, bài tập…", "Search lessons and exercises…"), ("Không tìm thấy bài nào.", "Nothing found."), ("Xem tất cả {n} kết quả", "See all {n} results"),
    ("Tìm trên trang", "Search"), ("Kết quả cho", "Results for"), ("kết quả", "results"),
    ("Gõ tên bài, tên thuật toán hoặc tên linh kiện vào ô tìm kiếm, có dấu hay không dấu đều được. Hoặc chọn một môn:", "Type a lesson, algorithm or component name into the search box. Or pick a subject:"),
    # trình biên dịch
    ("Trình biên dịch trực tuyến", "Online compiler"),
    ("Viết và chạy Python, C, C++, Rust và SQL ngay trên trình duyệt, không cần cài gì và không cần tài khoản.", "Write and run Python, C, C++, Rust and SQL right in the browser, with nothing to install and no account."),
    ("Python, C, C++ và SQL chạy trong trình duyệt của bạn, không gửi đi đâu; riêng Rust chạy ở Rust Playground. Bản nháp được giữ lại cho lần sau.", "Python, C, C++ and SQL run in your browser and are sent nowhere; Rust alone runs on the Rust Playground. Your draft is kept for next time."),
    ("Rust bản ổn định mới nhất, edition 2024. Khi bạn bấm Chạy, mã được gửi tới play.rust-lang.org của Dự án Rust để dịch và chạy, nên đừng để mật khẩu hay dữ liệu riêng trong mã.", "Latest stable Rust, 2024 edition. When you press Run, the code is sent to the Rust Project's play.rust-lang.org to be compiled and run, so keep passwords and private data out of it."),
    ("Đọc dữ liệu bằng std::io, in kết quả bằng println! và không in thêm lời dẫn. Dùng được thư viện chuẩn, edition 2024. Khi bạn bấm chạy, mã và input được gửi tới play.rust-lang.org của Dự án Rust để dịch và chạy, nên đừng để dữ liệu riêng trong mã. Nhấn Esc rồi Tab để rời ô soạn mã.", "Read input with std::io, print with println! and print nothing extra. The standard library is available, 2024 edition. When you run it, the code and input are sent to the Rust Project's play.rust-lang.org to be compiled and run, so keep private data out of it. Press Esc, then Tab, to leave the editor."),
    ("Xem lời giải mẫu bằng Rust", "Show the sample solution in Rust"), ("Đang gửi mã tới Rust Playground…", "Sending the code to the Rust Playground…"),
    ("Không nối được tới Rust Playground. Hãy kiểm tra kết nối mạng rồi thử lại.", "Could not reach the Rust Playground. Check your connection and try again."),
    ("Không nối được tới Rust Playground. Hãy kiểm tra kết nối mạng rồi thử lại, hoặc dùng cách dán output.", "Could not reach the Rust Playground. Check your connection and try again, or paste your output instead."),
    ("Rust Playground (play.rust-lang.org, của Dự án Rust) dịch và chạy mã Rust. Khi bạn bấm chạy một chương trình Rust, trình duyệt gửi thẳng mã và input của chương trình đó tới đây, nên Rust Playground thấy mã và địa chỉ IP của bạn. Trang không kèm tên, email hay tài khoản.", "The Rust Playground (play.rust-lang.org, run by the Rust Project) compiles and runs Rust code. When you run a Rust program, your browser sends that program and its input straight there, so the Rust Playground sees the code and your IP address. The site adds no name, email or account."),
    ("Ngôn ngữ", "Language"), ("Mở chương trình mẫu", "Open a sample program"), ("Thay mã đang soạn bằng chương trình mẫu?", "Replace the code you are editing with the sample?"), ("Chọn một mẫu", "Choose a sample"),
    ("Ctrl + Enter để chạy. Nhấn Esc rồi Tab để rời ô soạn mã.", "Ctrl + Enter to run. Press Esc, then Tab, to leave the editor."), ("Dừng lại", "Stop"), ("Viết lại từ đầu", "Start over"), ("Tải tệp về", "Download file"),
    ("Dữ liệu nhập (input)", "Input data"), ("Bấm Chạy để xem kết quả ở đây.", "Press Run to see the result here."), ("Kết quả in ra", "Output"),
    ("Bản Clang này theo chuẩn C17 và C++20, không có luồng, tệp và mạng; ngoại lệ (throw) bị tắt.", "This Clang follows C17 and C++20, without threads, files or network; exceptions (throw) are disabled."),
    ("Muốn xem mã chạy từng dòng? Dùng", "Want to watch the code run line by line? Use the"),
    ("SQL chạy trên SQLite trong bộ nhớ: mỗi lần chạy bắt đầu từ cơ sở dữ liệu trống, nên hãy để cả lệnh tạo bảng trong mã.", "SQL runs on in-memory SQLite: every run starts from an empty database, so keep the CREATE TABLE statements in your code."),
    ("Muốn có đề và được chấm? Sang", "Want a task and a grade? Go to"), ("Muốn cài trên máy? Xem", "Want it on your own machine? See"),
    ("Chạy quá lâu nên đã bị dừng. Hãy xem lại các vòng lặp.", "Stopped because it ran too long. Check your loops."), ("Đã dừng theo yêu cầu.", "Stopped as you asked."), ("Đã chạy xong trong", "Finished in"),
    ("Chương trình bị lỗi:", "The program failed:"), ("Lỗi biên dịch:", "Compile error:"),
    ("Không tải được Python. Hãy kiểm tra kết nối mạng rồi thử lại.", "Could not load Python. Check your connection and try again."),
    ("Không tải được trình biên dịch C/C++. Hãy kiểm tra kết nối mạng rồi thử lại.", "Could not load the C/C++ compiler. Check your connection and try again."),
    # xem thuật toán chạy
    ("Dán mã Python của bạn và xem nó chạy từng dòng: mảng, bảng, đồ thị, cây và danh sách liên kết được vẽ thành hình.", "Paste your Python code and watch it run line by line: arrays, tables, graphs, trees and linked lists are drawn as pictures."),
    ("Mã Python của bạn", "Your Python code"), ("Đặt tên thế nào để có hình?", "How do I name things to get a picture?"),
    ("Danh sách số, xâu, từ điển, tập hợp và bảng hai chiều được vẽ tự động.", "Lists, strings, dictionaries, sets and two-dimensional tables are drawn automatically."),
    ("Đồ thị: danh sách kề đánh số từ 0, tên biến", "Graphs: an adjacency list numbered from 0, in a variable named"), ("Cây: lớp có thuộc tính", "Trees: a class with the attributes"),
    ("Danh sách liên kết: lớp có thuộc tính", "Linked lists: a class with the attributes"), ("Chạy từng bước", "Run step by step"),
    ("Muốn học theo bài có giảng giải và kiểm tra tính đúng? Mở", "Want lessons with explanations and correctness checks? Open"), ("các bài thuật toán", "the algorithm lessons"),
    ("Bước {i}/{n}, dòng {d}", "Step {i}/{n}, line {d}"), ("Trả về", "Returns"), ("Chỉ ghi {n} bước đầu", "Only the first {n} steps are recorded"), ("Đã ghi {n} bước.", "Recorded {n} steps."), ("Lỗi ở dòng {d}:", "Error on line {d}:"),
    # dựng mạch
    ("Tự đặt linh kiện, Arduino Uno, STM32 hay ESP32 lên lưới, nối dây, viết mã điều khiển và xem mạch chạy ngay trên trình duyệt.", "Place components, an Arduino Uno, STM32 or ESP32 on a grid, wire them, write the code and watch the circuit run in your browser."),
    ("Vi điều khiển: Arduino, STM32, ESP32", "Microcontrollers: Arduino, STM32, ESP32"),
    ("Đã biết định luật Ohm. Đi từ chân ra và LED tới nút nhấn, cảm biến, PWM, rơ-le, rồi tự viết mã ở khung dựng mạch.", "You know Ohm's law. Go from output pins and LEDs to buttons, sensors, PWM and relays, then write your own code in the circuit builder."),
    ("Nền tảng cần có", "What you need first"), ("Chân ra và chân vào", "Output and input pins"), ("Nối với cảm biến và điện áp khác", "Connecting sensors and other voltages"), ("Điều khiển tải", "Driving loads"), ("Để bo khởi động đúng", "Making the board boot correctly"),
    ("Đặt thêm một bo vi điều khiển thì viết được mã cho nó.", "Add a microcontroller board and you can write code for it."), ("Vi điều khiển", "Microcontrollers"),
    ("Chương này có mạch mẫu kèm mã: mở", "There are samples with code for this chapter: open"), (", rồi chọn trong danh sách mạch mẫu.", ", then pick one from the sample list."),
    ("Chọn linh kiện, bấm hoặc kéo trên lưới để đặt, kéo từ chân này sang chân kia để nối dây. Mạch chạy lại sau mỗi lần sửa và tự lưu trong trình duyệt này.",
     "Pick a component, click or drag on the grid to place it, and drag from one pin to another to wire them. The circuit re-runs after every change and is saved in this browser."),
    ("Transistor, diode, op-amp và chân của bo ở đây là mô hình dùng để học, nên số đo sẽ lệch so với linh kiện thật. Muốn học từng mạch có công thức và ví dụ? Mở",
     "The transistors, diodes, op amps and board pins here are teaching models, so readings differ from real parts. Want lessons on each circuit with formulas and examples? Open"),
    ("Mã này không có dòng nào chạy được.", "This code has no line that runs."),
)


def chu_chay(lang):
    """Chữ mà các trang chạy mã đưa cho JavaScript."""
    return {k: dich(v, lang) for k, v in {
        "chuaCoMa": "Hãy viết mã trước khi chạy.", "dangTai": "Đang tải Python, lần đầu có thể mất nửa phút…", "dangTaiC": "Đang tải trình biên dịch C/C++, lần đầu có thể mất một phút…",
        "dangTaiRs": "Đang gửi mã tới Rust Playground…", "hongTaiRs": "Không nối được tới Rust Playground. Hãy kiểm tra kết nối mạng rồi thử lại.",
        "dangChay": "Đang chạy…", "dangCho": "Đang chờ khối mã trước…", "hongTai": "Không tải được Python. Hãy kiểm tra kết nối mạng rồi thử lại.", "hongTaiC": "Không tải được trình biên dịch C/C++. Hãy kiểm tra kết nối mạng rồi thử lại.",
        "quaLau": "Chạy quá lâu nên đã bị dừng. Hãy xem lại các vòng lặp.", "dichLau": "Dịch quá 60 giây nên đã bị dừng.", "daDung": "Đã dừng theo yêu cầu.", "loiDich": "Lỗi biên dịch:",
        "coLoi": "Chương trình bị lỗi:", "chayXong": "Đã chạy xong trong", "buocChinh": "Bước {i}/{n}, dòng {d}", "buoc": "Bước {i}/{n}, dòng {d}, hàm {h}", "long": " (lời gọi lồng mức {m})",
        "traVe": "Trả về", "cat": "Chỉ ghi {n} bước đầu", "lai": "Chạy lại từ đầu", "phat": "Chạy mô phỏng", "tamDung": "Tạm dừng", "daGhi": "Đã ghi {n} bước.", "loiDong": "Lỗi ở dòng {d}:",
        "khongBuoc": "Mã này không có dòng nào chạy được."}.items()}


# (tên vi, tên en, mã, input)
VI_DU_XEM = [
    ("Sắp xếp nổi bọt", "Bubble sort", """a = [5, 3, 8, 1, 9, 2]
n = len(a)
for i in range(n):
    for j in range(n - 1 - i):
        if a[j] > a[j + 1]:
            a[j], a[j + 1] = a[j + 1], a[j]
print(a)
"""),
    ("Tìm kiếm nhị phân", "Binary search", """def search(a, x):
    left, right = 0, len(a) - 1
    while left <= right:
        mid = (left + right) // 2
        if a[mid] == x:
            return mid
        if a[mid] < x:
            left = mid + 1
        else:
            right = mid - 1
    return -1

print(search([2, 5, 7, 11, 13, 17, 19, 23], 17))
"""),
    ("Quy hoạch động: cái túi", "Dynamic programming: knapsack", """weight = [2, 3, 4]
value = [3, 4, 6]
W = 6
best = [[0] * (W + 1) for _ in range(len(weight) + 1)]
for i in range(1, len(weight) + 1):
    for w in range(W + 1):
        best[i][w] = best[i - 1][w]
        if weight[i - 1] <= w:
            best[i][w] = max(best[i][w], best[i - 1][w - weight[i - 1]] + value[i - 1])
print(best[-1][W])
"""),
    ("Duyệt đồ thị theo chiều rộng", "Breadth-first search", """from collections import deque

adj = [[1, 2], [0, 3], [0, 3, 4], [1, 2, 5], [2, 5], [3, 4]]
dist = [-1] * len(adj)
dist[0] = 0
queue = deque([0])
while queue:
    u = queue.popleft()
    for v in adj[u]:
        if dist[v] == -1:
            dist[v] = dist[u] + 1
            queue.append(v)
print(dist)
"""),
    ("Cây tìm kiếm nhị phân", "Binary search tree", """class Node:
    def __init__(self, val):
        self.val = val
        self.left = None
        self.right = None

def insert(node, val):
    if node is None:
        return Node(val)
    if val < node.val:
        node.left = insert(node.left, val)
    else:
        node.right = insert(node.right, val)
    return node

root = None
for x in [8, 3, 10, 1, 6, 14]:
    root = insert(root, x)
"""),
    ("Đảo ngược danh sách liên kết", "Reverse a linked list", """class Node:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

head = Node(1, Node(2, Node(3, Node(4))))
prev = None
cur = head
while cur:
    after = cur.next
    cur.next = prev
    prev = cur
    cur = after
head = prev
"""),
    ("Đệ quy: tháp Hà Nội", "Recursion: Tower of Hanoi", """pegs = {"A": [3, 2, 1], "B": [], "C": []}

def move(n, src, mid, dst):
    if n == 0:
        return
    move(n - 1, src, dst, mid)
    pegs[dst].append(pegs[src].pop())
    move(n - 1, mid, src, dst)

move(3, "A", "B", "C")
print(pegs)
"""),
]
# (ngôn ngữ, tên vi, tên en, mã, input)
VI_DU_DICH = [
    ("py", "Python: đếm từ", "Python: word count", """from collections import Counter

words = input().lower().split()
for word, count in Counter(words).most_common(5):
    print(f"{word:<10}{count}")
""", "to be or not to be that is the question"),
    ("py", "Python: số nguyên tố nhỏ hơn n", "Python: primes below n", """n = int(input())
sieve = [True] * n
primes = []
for i in range(2, n):
    if sieve[i]:
        primes.append(i)
        for j in range(i * i, n, i):
            sieve[j] = False
print(len(primes), primes)
""", "60"),
    ("c", "C: con trỏ và mảng", "C: pointers and arrays", """#include <stdio.h>

void swap(int *a, int *b) {
    int t = *a;
    *a = *b;
    *b = t;
}

int main(void) {
    int n, a[100];
    if (scanf("%d", &n) != 1 || n < 1 || n > 100) return 1;
    for (int i = 0; i < n; i++) scanf("%d", &a[i]);
    for (int i = 0, j = n - 1; i < j; i++, j--) swap(&a[i], &a[j]);
    for (int i = 0; i < n; i++) printf("%d ", a[i]);
    printf("\\n");
    return 0;
}
""", "5\n1 2 3 4 5"),
    ("cpp", "C++: đường đi ngắn nhất (Dijkstra)", "C++: shortest paths (Dijkstra)", """#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<vector<pair<int, int>>> adj(n);
    while (m--) {
        int u, v, w;
        cin >> u >> v >> w;
        adj[u].push_back({v, w});
        adj[v].push_back({u, w});
    }
    vector<long long> dist(n, LLONG_MAX);
    priority_queue<pair<long long, int>, vector<pair<long long, int>>, greater<>> pq;
    pq.push({dist[0] = 0, 0});
    while (!pq.empty()) {
        auto [d, u] = pq.top();
        pq.pop();
        if (d > dist[u]) continue;
        for (auto [v, w] : adj[u])
            if (d + w < dist[v]) pq.push({dist[v] = d + w, v});
    }
    for (int i = 0; i < n; i++) cout << i << ": " << dist[i] << "\\n";
}
""", "4 5\n0 1 4\n0 2 1\n2 1 2\n1 3 5\n2 3 8"),
    ("rs", "Rust: đếm từ với HashMap", "Rust: counting words with a HashMap", """use std::collections::HashMap;
use std::io;

fn main() {
    let text = io::read_to_string(io::stdin()).unwrap();
    let mut count: HashMap<String, usize> = HashMap::new();
    for word in text.split_whitespace() {
        *count.entry(word.to_lowercase()).or_default() += 1;
    }
    let mut list: Vec<_> = count.into_iter().collect();
    list.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(&b.0)));
    for (word, n) in list {
        println!("{n} {word}");
    }
}
""", "the cat and the dog and the bird"),
    ("sql", "SQL: JOIN và hàm cửa sổ", "SQL: JOIN and window functions", """CREATE TABLE khach (id INTEGER PRIMARY KEY, ten TEXT);
CREATE TABLE don (id INTEGER PRIMARY KEY, khach_id INTEGER REFERENCES khach(id), ngay TEXT, tien INTEGER);
INSERT INTO khach VALUES (1, 'An'), (2, 'Binh'), (3, 'Chi');
INSERT INTO don VALUES (1, 1, '2026-01-05', 120), (2, 1, '2026-01-09', 80), (3, 2, '2026-01-07', 200), (4, 1, '2026-02-01', 50);

SELECT k.ten, COUNT(d.id) AS so_don, COALESCE(SUM(d.tien), 0) AS tong
FROM khach k LEFT JOIN don d ON d.khach_id = k.id
GROUP BY k.id ORDER BY tong DESC;

SELECT k.ten, d.ngay, d.tien, SUM(d.tien) OVER (PARTITION BY k.id ORDER BY d.ngay) AS luy_ke
FROM don d JOIN khach k ON k.id = d.khach_id
ORDER BY k.ten, d.ngay;
""", ""),
]


def vi_du_xem(lang):
    return [{"ten": en if lang == "en" else vi, "ma": ma} for vi, en, ma in VI_DU_XEM]


def vi_du_dich(lang):
    return [{"nn": nn, "ten": en if lang == "en" else vi, "ma": ma, "vao": vao} for nn, vi, en, ma, vao in VI_DU_DICH]
