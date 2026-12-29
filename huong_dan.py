"""Nội dung hai trang tra cứu: Cài đặt môi trường (/cai-dat) và Tài liệu tham khảo (/tai-lieu).
Chữ hiển thị dịch qua tieng_anh.json; phần nằm giữa hai dấu ` là mã. Lệnh đối chiếu với tài liệu chính thức tháng 12/2026."""

HE = {"windows": "Windows", "linux": "Ubuntu / Linux", "macos": "macOS"}

# Mỗi khối: (loại, nội dung). chu: đoạn văn; buoc: các bước; lenh: lệnh chép được (nơi chạy, mã); luu: lưu ý;
# tien_ich: bảng extension; lien_ket: [(tên, địa chỉ)]
_TEP_THU = '''#include <iostream>

int main() {
    std::cout << "Hello\\n";
}'''

_CAI_DAT_VS = '''{
  "code-runner.runInTerminal": true,
  "code-runner.saveFileBeforeRun": true,
  "code-runner.executorMap": {
    "c": "cd $dir && gcc -std=c11 -Wall -Wextra -g $fileName -o $fileNameWithoutExt && $dir$fileNameWithoutExt",
    "cpp": "cd $dir && g++ -std=c++17 -Wall -Wextra -g $fileName -o $fileNameWithoutExt && $dir$fileNameWithoutExt",
    "python": "$pythonPath -u $fullFileName"
  },
  "editor.formatOnSave": true,
  "[python]": { "editor.defaultFormatter": "charliermarsh.ruff" }
}'''

_CONDA_DUNG = [
    ("chu", "Mỗi môn hoặc mỗi dự án nên có một môi trường riêng, để thư viện của dự án này không làm hỏng dự án kia. Tạo môi trường tên `hoc` rồi dùng thử:"),
    ("lenh", "", "conda create -n hoc -c conda-forge python=3.14 numpy matplotlib\nconda activate hoc\npython --version"),
    ("chu", "Các lệnh hay dùng: xem danh sách môi trường, ghi lại để máy khác dựng y hệt, dựng lại từ tệp, thoát và xoá."),
    ("lenh", "", "conda env list\nconda env export --from-history > environment.yml\nconda env create -f environment.yml\nconda deactivate\nconda env remove -n hoc"),
    ("chu", "Không muốn `(base)` tự bật mỗi khi mở terminal:"),
    ("lenh", "", "conda config --set auto_activate_base false"),
    ("chu", "Trong VS Code, nhấn `Ctrl+Shift+P` (macOS: `Cmd+Shift+P`), chọn `Python: Select Interpreter` rồi chọn môi trường `hoc`."),
    ("luu", "Lần đầu dùng kho mặc định của Anaconda, conda có thể hỏi bạn đồng ý điều khoản. Anaconda có thể yêu cầu doanh nghiệp mua giấy phép; `-c conda-forge` lấy gói từ kho cộng đồng."),
]

_ESP_DUNG = [
    ("chu", "Dùng trong VS Code: tạo Profile tên `ESP32` (biểu tượng bánh răng, mục Profiles) rồi cài extension vào đó."),
    ("lenh", "", 'code --profile "ESP32" --install-extension espressif.esp-idf-extension --install-extension ms-vscode.cpptools'),
    ("buoc", ["Nhấn `F1`, chạy `ESP-IDF: Select Current ESP-IDF Version` và chọn bản vừa cài.",
              "Chạy `ESP-IDF: New Project` và chọn ví dụ `hello_world`.",
              "Chạy `ESP-IDF: Set Espressif Device Target` để chọn đúng chip, ví dụ esp32, esp32s3 hoặc esp32c3.",
              "Cắm mạch, chạy `ESP-IDF: Select Port to Use`, rồi lần lượt `Build your Project`, `Flash Your Project` và `Monitor Device`."]),
    ("chu", "Dùng bằng dòng lệnh: `eim shell` mở một terminal đã nạp sẵn ESP-IDF. Trong đó chạy tiếp các lệnh dưới. Thoát màn hình theo dõi bằng `Ctrl+]`."),
    ("lenh", "", "eim shell"),
    ("lenh", "", "idf.py create-project hello\ncd hello\nidf.py set-target esp32\nidf.py build\nidf.py flash monitor"),
]

_STM_DUNG = [
    ("chu", "Cách nên dùng: bộ extension chính thức của ST. Nó tự tải trình biên dịch ARM, CMake và công cụ nạp, nên không cần cài tay. Tạo Profile tên `STM32` (biểu tượng bánh răng, mục Profiles) trước, vì bộ này dùng clangd, dễ báo lỗi chồng với extension C/C++ của Microsoft."),
    ("lenh", "", 'code --profile "STM32" --install-extension stmicroelectronics.stm32-vscode-extension'),
    ("buoc", ["Tải STM32CubeMX từ trang của ST (có thể phải đăng ký tài khoản miễn phí).",
              "Trong CubeMX chọn chip hoặc bo mạch, cấu hình chân; ở `Project Manager` đặt `Toolchain / IDE` là `CMake`, rồi bấm `Generate Code`.",
              "Mở thư mục vừa sinh bằng VS Code với Profile `STM32`, đồng ý khi extension hỏi cấu hình dự án.",
              "Cắm ST-LINK, bấm Build, rồi `F5` để nạp và gỡ lỗi."]),
]

_NAP = "arm-none-eabi-gcc --version\narm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -Wall -c main.c -o main.o\nst-info --probe\nst-flash write firmware.bin 0x08000000"
_NAP_CHU = "Kiểm tra trình biên dịch, dịch thử một tệp cho Cortex-M4, tìm mạch ST-LINK và nạp tệp `.bin`. Đổi `-mcpu` theo chip của bạn."

# (khoá, tiêu đề, một câu nói mục này để làm gì, {hệ điều hành: các khối})
MUC = [
    ("vscode", "VS Code và Git", "Trình soạn thảo dùng chung cho mọi mục bên dưới.", {
        "windows": [
            ("lenh", "PowerShell", "winget install -e --id Microsoft.VisualStudioCode\nwinget install -e --id Git.Git"),
            ("chu", "Hoặc tải bản User setup từ trang chủ. Cài xong, mở lại terminal và kiểm tra:"),
            ("lenh", "PowerShell", "code --version\ngit --version"),
        ],
        "linux": [
            ("chu", "Ubuntu và Debian. Máy ARM 64 bit thì đổi `linux-deb-x64` thành `linux-deb-arm64`."),
            ("lenh", "Terminal", "sudo apt update && sudo apt install -y wget git\nwget -O code.deb 'https://code.visualstudio.com/sha/download?build=stable&os=linux-deb-x64'\nsudo apt install ./code.deb"),
            ("chu", "Khi được hỏi, đồng ý thêm kho của Microsoft để VS Code tự cập nhật. Fedora và bản khác: xem trang chủ."),
            ("lenh", "Terminal", "code --version\ngit --version"),
        ],
        "macos": [
            ("chu", "Homebrew là trình quản lý gói mà các mục sau đều dùng. Cài một lần, rồi làm theo hai dòng `Next steps` nó in ra để thêm `brew` vào PATH."),
            ("lenh", "Terminal", '/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'),
            ("lenh", "Terminal", "brew install --cask visual-studio-code\nbrew install git\ncode --version"),
        ],
    }),
    ("cpp", "Trình biên dịch C và C++", "VS Code chỉ soạn thảo; muốn chạy C/C++ phải có trình biên dịch và trình gỡ lỗi.", {
        "windows": [
            ("chu", "MSYS2 mang GCC, GDB và các thư viện lên Windows, quản lý bằng lệnh `pacman`. Cần Windows 10 (1809) 64 bit trở lên."),
            ("lenh", "PowerShell", "winget install -e --id MSYS2.MSYS2"),
            ("chu", "Mở `MSYS2 UCRT64` trong Start Menu (không phải `MSYS2 MSYS`). Cập nhật trước; nếu cửa sổ tự đóng thì mở lại và chạy lệnh này lần nữa."),
            ("lenh", "MSYS2 UCRT64", "pacman -Syu"),
            ("chu", "Bộ biên dịch và công cụ xây dựng. Hỏi chọn gói thì nhấn Enter để lấy tất cả."),
            ("lenh", "MSYS2 UCRT64", "pacman -S --needed base-devel mingw-w64-ucrt-x86_64-toolchain mingw-w64-ucrt-x86_64-cmake mingw-w64-ucrt-x86_64-ninja mingw-w64-ucrt-x86_64-clang-tools-extra"),
            ("chu", "Thư viện hay dùng, cài khi cần: Boost, Eigen (ma trận), fmt, JSON, GoogleTest, OpenSSL và curl."),
            ("lenh", "MSYS2 UCRT64", "pacman -S --needed mingw-w64-ucrt-x86_64-boost mingw-w64-ucrt-x86_64-eigen3 mingw-w64-ucrt-x86_64-fmt mingw-w64-ucrt-x86_64-nlohmann-json mingw-w64-ucrt-x86_64-gtest mingw-w64-ucrt-x86_64-openssl mingw-w64-ucrt-x86_64-curl"),
            ("buoc", ["Mở Start, tìm `environment variables`, chọn `Edit environment variables for your account`.",
                      "Chọn `Path`, bấm `Edit`, `New`, dán `C:\\msys64\\ucrt64\\bin`.",
                      "Để dòng này ở cuối danh sách, bấm OK rồi mở lại terminal và VS Code."]),
            ("luu", "GDB của MSYS2 kéo theo một bản `python.exe` trong cùng thư mục. Đặt đường dẫn MSYS2 lên đầu PATH thì lệnh `python` sẽ gọi nhầm bản đó và `pip` báo lỗi."),
            ("lenh", "PowerShell", "g++ --version\ngdb --version\ncmake --version"),
        ],
        "linux": [
            ("lenh", "Terminal", "sudo apt install -y build-essential gdb cmake ninja-build clangd clang-format pkg-config"),
            ("chu", "Thư viện hay dùng, cài khi cần: Boost, Eigen (ma trận), fmt, JSON, GoogleTest, OpenSSL và curl."),
            ("lenh", "Terminal", "sudo apt install -y libboost-all-dev libeigen3-dev libfmt-dev nlohmann-json3-dev libgtest-dev libssl-dev libcurl4-openssl-dev"),
            ("lenh", "Terminal", "g++ --version\ngdb --version\ncmake --version"),
        ],
        "macos": [
            ("chu", "Bộ công cụ của Apple có sẵn Clang, `make` và trình gỡ lỗi LLDB. Lệnh `g++` trên macOS thật ra là Clang."),
            ("lenh", "Terminal", "xcode-select --install"),
            ("lenh", "Terminal", "brew install cmake ninja"),
            ("chu", "Clang không có `bits/stdc++.h`. Bài nào dùng tệp đó thì cài thêm GCC và gọi bằng tên có số phiên bản; lệnh thứ hai cho biết tên."),
            ("lenh", "Terminal", 'brew install gcc\nls "$(brew --prefix)/bin" | grep "^g++"'),
            ("chu", "Thư viện hay dùng, cài khi cần: Boost, Eigen (ma trận), fmt, JSON, GoogleTest, OpenSSL và curl."),
            ("lenh", "Terminal", "brew install boost eigen fmt nlohmann-json googletest openssl curl"),
            ("lenh", "Terminal", "clang++ --version\nlldb --version\ncmake --version"),
        ],
    }),
    ("rust", "Rust", "rustup cài và cập nhật trình biên dịch rustc, trình quản lý gói cargo, clippy và rustfmt.", {
        "windows": [
            ("chu", "Rust trên Windows cần bộ liên kết của Microsoft: chọn `Desktop development with C++` khi cài Visual Studio Build Tools."),
            ("lenh", "PowerShell", "winget install -e --id Microsoft.VisualStudio.2022.BuildTools --override \"--wait --passive --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended\"\nwinget install -e --id Rustlang.Rustup"),
            ("chu", "`cargo new` tạo dự án, `cargo run` dịch rồi chạy. Cập nhật Rust bằng `rustup update`."),
            ("lenh", "PowerShell", "rustc --version\ncargo new hello\ncd hello\ncargo run"),
            ("chu", "Rust cho vi điều khiển: thêm đích dịch của chip rồi cài công cụ. Dòng thứ nhất cho STM32F103, dòng thứ hai cho ESP32-C3."),
            ("lenh", "PowerShell", "rustup target add thumbv7m-none-eabi\nrustup target add riscv32imc-unknown-none-elf\ncargo install --locked flip-link espflash esp-generate"),
        ],
        "linux": [
            ("lenh", "Terminal", "sudo apt install -y build-essential curl\ncurl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh\n. \"$HOME/.cargo/env\""),
            ("chu", "`cargo new` tạo dự án, `cargo run` dịch rồi chạy. Cập nhật Rust bằng `rustup update`."),
            ("lenh", "Terminal", "rustc --version\ncargo new hello\ncd hello\ncargo run"),
            ("chu", "Rust cho vi điều khiển: thêm đích dịch của chip rồi cài công cụ. Dòng thứ nhất cho STM32F103, dòng thứ hai cho ESP32-C3."),
            ("lenh", "Terminal", "rustup target add thumbv7m-none-eabi\nrustup target add riscv32imc-unknown-none-elf\ncargo install --locked flip-link espflash esp-generate"),
        ],
        "macos": [
            ("lenh", "Terminal", "xcode-select --install\ncurl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh\n. \"$HOME/.cargo/env\""),
            ("chu", "`cargo new` tạo dự án, `cargo run` dịch rồi chạy. Cập nhật Rust bằng `rustup update`."),
            ("lenh", "Terminal", "rustc --version\ncargo new hello\ncd hello\ncargo run"),
            ("chu", "Rust cho vi điều khiển: thêm đích dịch của chip rồi cài công cụ. Dòng thứ nhất cho STM32F103, dòng thứ hai cho ESP32-C3."),
            ("lenh", "Terminal", "rustup target add thumbv7m-none-eabi\nrustup target add riscv32imc-unknown-none-elf\ncargo install --locked flip-link espflash esp-generate"),
        ],
    }),
    ("python", "Python", "Bản Python cơ bản. Nếu bạn cài Miniconda ở mục sau thì đã có sẵn Python và bỏ qua được mục này.", {
        "windows": [
            ("chu", "Cài Python install manager, bộ cài mới của python.org, rồi dùng nó để cài Python."),
            ("lenh", "PowerShell", "winget install -e --id Python.PythonInstallManager"),
            ("lenh", "PowerShell", "py install 3.14\npy -V:3.14 --version"),
            ("chu", "Mỗi dự án một môi trường ảo, tạo trong thư mục dự án:"),
            ("lenh", "PowerShell", "py -V:3.14 -m venv .venv\n.venv\\Scripts\\Activate.ps1\npython -m pip install numpy"),
            ("luu", "PowerShell báo không được chạy script thì chạy một lần: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`."),
        ],
        "linux": [
            ("lenh", "Terminal", "sudo apt install -y python3 python3-venv python3-pip\npython3 --version"),
            ("chu", "Mỗi dự án một môi trường ảo, tạo trong thư mục dự án:"),
            ("lenh", "Terminal", "python3 -m venv .venv\nsource .venv/bin/activate\npython -m pip install numpy"),
            ("luu", "Lỗi `externally-managed-environment` nghĩa là bạn đang cài gói vào Python của hệ điều hành. Hãy bật môi trường ảo; đừng dùng `sudo pip` hay `--break-system-packages`."),
        ],
        "macos": [
            ("lenh", "Terminal", "brew install python\npython3 --version"),
            ("chu", "Mỗi dự án một môi trường ảo, tạo trong thư mục dự án:"),
            ("lenh", "Terminal", "python3 -m venv .venv\nsource .venv/bin/activate\npython -m pip install numpy"),
        ],
    }),
    ("miniconda", "Miniconda", "Quản lý nhiều môi trường, mỗi môi trường có phiên bản Python và thư viện riêng.", {
        "windows": [
            ("lenh", "PowerShell", "winget install -e --id Anaconda.Miniconda3"),
            ("chu", "Hoặc tải bộ cài từ trang chủ: chọn `Just Me`, đường dẫn không có dấu cách và không có dấu tiếng Việt, và không tích ô thêm vào PATH."),
            ("chu", "Mở `Anaconda Prompt` trong Start Menu, chạy lệnh dưới để dùng được `conda` trong PowerShell và VS Code, rồi mở lại terminal."),
            ("lenh", "Anaconda Prompt", "conda init powershell\nconda --version"),
            *_CONDA_DUNG,
        ],
        "linux": [
            ("chu", "Máy ARM 64 bit thì đổi `x86_64` thành `aarch64`. Khi bộ cài hỏi có khởi tạo conda không, trả lời `yes`."),
            ("lenh", "Terminal", "curl -O https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh\nbash Miniconda3-latest-Linux-x86_64.sh\nsource ~/.bashrc\nconda --version"),
            *_CONDA_DUNG,
        ],
        "macos": [
            ("chu", "Lệnh dưới dành cho máy chip Apple (M1 trở lên). Khi bộ cài hỏi có khởi tạo conda không, trả lời `yes`."),
            ("lenh", "Terminal", "curl -O https://repo.anaconda.com/miniconda/Miniconda3-latest-MacOSX-arm64.sh\nbash Miniconda3-latest-MacOSX-arm64.sh\nsource ~/.zshrc\nconda --version"),
            ("luu", "Anaconda đã ngừng làm gói cho Mac chip Intel; bản cuối là 25.7. Máy Intel nên dùng Python của Homebrew ở mục trên."),
            *_CONDA_DUNG,
        ],
    }),
    ("tien-ich", "Extension cho VS Code", "Cài bằng lệnh cho nhanh, hoặc tìm theo mã trong mục Extensions (`Ctrl+Shift+X`).", {he: [
        ("tien_ich", "Nên cài", [
            ("C/C++ Extension Pack", "ms-vscode.cpptools-extension-pack", "Gợi ý mã, gỡ lỗi C/C++, kèm CMake Tools"),
            ("Python", "ms-python.python", "Tự cài kèm Pylance, Python Debugger và Python Environments"),
            ("Code Runner", "formulahendry.code-runner", "Chạy nhanh tệp đang mở bằng một nút"),
            ("Ruff", "charliermarsh.ruff", "Bắt lỗi và tự định dạng mã Python"),
            ("Error Lens", "usernamehw.errorlens", "Hiện lỗi ngay cạnh dòng mã"),
            ("Jupyter", "ms-toolsai.jupyter", "Chạy sổ tay `.ipynb`"),
        ]),
        ("tien_ich", "Cài khi cần", [
            ("GitLens", "eamodio.gitlens", "Xem ai sửa dòng nào, khi nào"),
            ("Remote - SSH", "ms-vscode-remote.remote-ssh", "Sửa mã trên máy chủ hoặc Raspberry Pi"),
            *([("WSL", "ms-vscode-remote.remote-wsl", "Dùng Ubuntu ngay trong Windows; cài WSL bằng `wsl --install`")] if he == "windows" else []),
            *([("CodeLLDB", "vadimcn.vscode-lldb", "Gỡ lỗi C++ và Rust bằng LLDB, hợp với macOS")] if he == "macos" else []),
            ("rust-analyzer", "rust-lang.rust-analyzer", "Gợi ý mã, báo lỗi ngay khi gõ và xem kiểu dữ liệu trong Rust"),
            ("Serial Monitor", "ms-vscode.vscode-serial-monitor", "Đọc cổng COM của mạch"),
            ("Code Spell Checker", "streetsidesoftware.code-spell-checker", "Bắt lỗi chính tả tiếng Anh trong mã"),
        ]),
        ("luu", "`Python Extension Pack` của Don Jayamanne không cập nhật từ 2021. Chỉ cần extension `Python` của Microsoft."),
        ("chu", "Nhấn `Ctrl+Shift+P` (macOS: `Cmd+Shift+P`), mở `Preferences: Open User Settings (JSON)` và thêm phần dưới. Code Runner khi đó chạy trong terminal nên nhập được dữ liệu, dùng đúng môi trường Python đang chọn và bật cảnh báo khi dịch C/C++."),
        ("lenh", "settings.json", _CAI_DAT_VS),
        ("chu", "Thử ngay: lưu tệp dưới thành `hello.cpp`, bấm nút chạy của Code Runner (`Ctrl+Alt+N`). Muốn dừng từng dòng để xem biến thì đặt điểm dừng và nhấn `F5`."),
        ("lenh", "hello.cpp", _TEP_THU),
    ] for he in HE}),
    ("stm32", "STM32 và ARM Cortex-M", "Viết, nạp và gỡ lỗi cho vi điều khiển STM32.", {
        "windows": [
            *_STM_DUNG,
            ("chu", "Cách dùng dòng lệnh hoặc Makefile: cài bộ công cụ ARM vào MSYS2."),
            ("lenh", "MSYS2 UCRT64", "pacman -S --needed mingw-w64-ucrt-x86_64-arm-none-eabi-toolchain mingw-w64-ucrt-x86_64-gdb-multiarch mingw-w64-ucrt-x86_64-openocd mingw-w64-ucrt-x86_64-stlink"),
            ("chu", _NAP_CHU), ("lenh", "MSYS2 UCRT64", _NAP),
        ],
        "linux": [
            *_STM_DUNG,
            ("chu", "Cách dùng dòng lệnh hoặc Makefile: cài bộ công cụ ARM từ kho của Ubuntu."),
            ("lenh", "Terminal", "sudo apt install -y gcc-arm-none-eabi libnewlib-arm-none-eabi libstdc++-arm-none-eabi-newlib gdb-multiarch openocd stlink-tools"),
            ("chu", _NAP_CHU), ("lenh", "Terminal", _NAP),
        ],
        "macos": [
            *_STM_DUNG,
            ("chu", "Cách dùng dòng lệnh hoặc Makefile: cài bộ công cụ ARM bằng Homebrew."),
            ("lenh", "Terminal", "brew install --cask gcc-arm-embedded\nbrew install open-ocd stlink"),
            ("chu", _NAP_CHU), ("lenh", "Terminal", _NAP),
        ],
    }),
    ("esp32", "ESP32 và ESP-IDF", "Từ ESP-IDF 6.0, Espressif khuyên cài bằng ESP-IDF Installation Manager (EIM).", {
        "windows": [
            ("lenh", "PowerShell", "winget install -e --id Espressif.EIM"),
            ("chu", "Mở ứng dụng `eim`, chọn `Start Installation` rồi `Start Easy Installation`. Nó tải ESP-IDF bản ổn định cùng trình biên dịch và công cụ nạp."),
            ("luu", "Không chạy ESP-IDF trong cửa sổ MSYS2; dùng PowerShell. Nếu đang bật môi trường conda, chạy `conda deactivate` trước."),
            *_ESP_DUNG,
        ],
        "linux": [
            ("chu", "Thêm kho EIM của Espressif rồi cài. `[trusted=yes]` lấy từ tài liệu của Espressif và khiến apt không kiểm chữ ký của kho này; không muốn vậy thì tải EIM từ trang chủ."),
            ("lenh", "Terminal", 'echo "deb [trusted=yes] https://dl.espressif.com/dl/eim/apt/ stable main" | sudo tee /etc/apt/sources.list.d/espressif.list\nsudo apt update\nsudo apt install eim'),
            ("chu", "Cài ESP-IDF bản ổn định. Nếu đang bật môi trường conda, chạy `conda deactivate` trước."),
            ("lenh", "Terminal", "eim install"),
            ("chu", "Cho phép tài khoản của bạn dùng cổng USB, rồi đăng xuất và đăng nhập lại:"),
            ("lenh", "Terminal", "sudo usermod -a -G dialout $USER"),
            *_ESP_DUNG,
        ],
        "macos": [
            ("lenh", "Terminal", "brew install libgcrypt glib pixman sdl2 libslirp dfu-util cmake python\nbrew tap espressif/eim\nbrew install eim"),
            ("chu", "Cài ESP-IDF bản ổn định. Nếu đang bật môi trường conda, chạy `conda deactivate` trước."),
            ("lenh", "Terminal", "eim install"),
            *_ESP_DUNG,
        ],
    }),
    ("loi", "Khi gặp lỗi", "Các lỗi cài đặt thường gặp và cách xử lý.", {he: [("loi", [
        *([("`g++` hoặc `code` không được nhận ra", "Đóng hẳn terminal và VS Code rồi mở lại. Vẫn lỗi thì xem lại đường dẫn trong PATH."),
           ("`python` mở Microsoft Store hoặc chạy nhầm bản", "Chạy `Get-Command python -All` để xem bản nào đứng trước. Tắt bí danh của Store ở Settings, mục `App execution aliases`."),
           ("Không thấy cổng COM", "Đổi cáp USB có dây dữ liệu, rồi cài driver CP210x hoặc CH340 theo chip USB trên mạch."),
           ] if he == "windows" else [
           ("`Permission denied` khi mở `/dev/ttyUSB0`", "Thêm tài khoản vào nhóm `dialout` như ở mục ESP32, rồi đăng xuất và đăng nhập lại."),
           ("Không thấy `/dev/ttyUSB0` hoặc `/dev/ttyACM0`", "Đổi cáp USB có dây dữ liệu, rồi chạy `sudo dmesg | tail` ngay sau khi cắm để xem mạch có được nhận không."),
           ] if he == "linux" else [
           ("Không tìm thấy lệnh `brew`", "Chạy lại hai dòng `Next steps` mà bộ cài Homebrew in ra, rồi mở lại terminal."),
           ("Không thấy cổng `/dev/cu.*`", "Đổi cáp USB có dây dữ liệu, rồi cài driver CP210x hoặc CH340 theo chip USB trên mạch."),
           ]),
        ("Build ESP-IDF hoặc STM32 lỗi khó hiểu", "Chuyển dự án sang đường dẫn ngắn, không có dấu cách và dấu tiếng Việt, ví dụ thư mục `code` ngay trong ổ đĩa hoặc thư mục nhà."),
        ("VS Code gạch đỏ `#include` nhưng vẫn dịch được", "Chạy `C/C++: Select IntelliSense Configuration` và chọn đúng trình biên dịch."),
        ("`ModuleNotFoundError` dù đã cài thư viện", "VS Code đang dùng Python khác. Chọn lại bằng `Python: Select Interpreter`, và cài bằng `python -m pip install`."),
    ])] for he in HE}),
]

# Mục tiêu học -> các mục cần cài
CAN_CAI = [("Học Python", ["vscode", "miniconda", "tien-ich"]), ("Học C, C++ và thuật toán", ["vscode", "cpp", "tien-ich"]), ("Học Rust", ["vscode", "rust", "tien-ich"]),
           ("Lập trình STM32", ["vscode", "stm32"]), ("Lập trình ESP32", ["vscode", "esp32"])]

# Viết tắt -> (tên sách, tác giả, ghi chú). Viết tắt là chữ đứng đầu cột nguồn trong DANH_MUC.
SACH = {
    "Thuật toán": {
        "GT": ("Giáo trình Cấu trúc dữ liệu và Giải thuật INT1306", "PTIT", "Đủ 7 chương"),
        "AN": ("Algorithms Notes for Professionals", "GoalKicker", "Sách mở, tổng hợp từ Stack Overflow"),
    },
    "Lập trình": {
        "LP": ("Learn Python The Hard Way", "Zed A. Shaw", "Bản 3 (mới nhất: bản 5, 2024)"),
        "PC": ("Python Crash Course", "Eric Matthes", "Bản 3"),
        "SP": ("Serious Python", "Julien Danjou", ""),
        "LC": ("Learn C the Hard Way", "Zed A. Shaw", ""),
        "TC": ("A Tour of C++", "Bjarne Stroustrup", "Bản 2 (mới nhất: bản 3, 2022)"),
        "EM": ("Effective Modern C++", "Scott Meyers", ""),
    },
    "Kiến trúc máy tính": {
        "PH": ("Computer Organization and Design", "David A. Patterson, John L. Hennessy", "Bản 4 (mới nhất: bản 6, 2020)"),
        "PP": ("Introduction to Computing Systems", "Yale N. Patt, Sanjay J. Patel", "Bản 2 (mới nhất: bản 3, 2020)"),
    },
    "Cơ sở dữ liệu, Git, Docker, hệ điều hành": {
        "PG": ("PostgreSQL 19 Documentation", "PostgreSQL Global Development Group", ""),
        "SQ": ("SQLite Documentation", "SQLite", ""),
        "UL": ("Use The Index, Luke", "Markus Winand", ""),
        "GD": ("gitdatamodel: Git's core data model", "Git", ""),
        "GM": ("Git Reference", "Git", ""),
        "PO": ("Pro Git", "Scott Chacon, Ben Straub", "Bản 2"),
        "DK": ("Docker Docs", "Docker", ""),
        "OI": ("OCI Image Format Specification", "Open Container Initiative", ""),
        "OS": ("Operating Systems: Three Easy Pieces 1.10", "Remzi H. Arpaci-Dusseau, Andrea C. Arpaci-Dusseau", ""),
        "LK": ("The Linux Kernel documentation", "kernel.org", ""),
    },
    "Linux và bảo mật": {
        "LB": ("Linux Bible", "Christopher Negus", "Bản 11"),
        "BH": ("Black Hat Python", "Justin Seitz, Tim Arnold", "Bản 2"),
        "HK": ("Hacking: Beginner to Expert Guide", "", ""),
        "EH": ("Certified Ethical Hacker v13", "EC-Council", "Giáo trình 20 module"),
    },
    "Chuẩn bảo mật 2025–2026": {
        "OW": ("OWASP Top 10:2025", "OWASP", ""),
        "OA": ("OWASP Top 10 for Agentic Applications 2026", "OWASP GenAI Security Project", ""),
        "NI": ("NIST SP 800-63B-4: Authentication and Authenticator Management", "NIST", "2025"),
        "RF": ("RFC 9700: Best Current Practice for OAuth 2.0 Security", "IETF", "2025"),
        "NQ": ("NIST IR 8547: Transition to Post-Quantum Cryptography Standards", "NIST", "2026"),
    },
    "Vi mạch và điện tử": {
        "FD": ("DC Electrical Circuit Analysis: A Practical Approach 1.0.14", "James M. Fiore", "2025"),
        "FA": ("AC Electrical Circuit Analysis: A Practical Approach 1.1.13", "James M. Fiore", "2025"),
        "KD": ("Lessons In Electric Circuits, Volume I: DC, 5th ed.", "Tony R. Kuphaldt", "2021"),
        "KS": ("Lessons In Electric Circuits, Volume III: Semiconductors, 5th ed.", "Tony R. Kuphaldt", "2021"),
        "RL": ("Fundamentals of Logic Design", "Charles H. Roth, Larry L. Kinney", ""),
        "FR": ("Design with Operational Amplifiers and Analog Integrated Circuits", "Sergio Franco", ""),
        "RZ": ("Design of Analog CMOS Integrated Circuits", "Behzad Razavi", ""),
        "WK": ("Digital Design: Principles and Practices, 5th ed.", "John F. Wakerly", ""),
        "FL": ("Digital Fundamentals, 11th ed.", "Thomas L. Floyd", ""),
        "GR": ("Analysis and Design of Analog Integrated Circuits", "Paul R. Gray, Paul J. Hurst, Stephen H. Lewis, Robert G. Meyer", "Bản 5 (mới nhất: bản 6, 2024)"),
    },
    "Vi điều khiển": {
        "ST": ("STM32F103x8, STM32F103xB datasheet (DS5319 Rev 20)", "STMicroelectronics", "2025"),
        "AT": ("ATmega328P datasheet (7810D)", "Atmel (Microchip)", "2015"),
        "EA": ("ESP32-S3 Series Datasheet v2.2", "Espressif Systems", ""),
        "EB": ("ESP32-C3 Series Datasheet v2.5", "Espressif Systems", ""),
        "EC": ("ESP32-C5 Series Datasheet v1.5", "Espressif Systems", ""),
    },
}

# trang chính thức của sách: bản đọc miễn phí nếu có, không thì trang của tác giả hoặc nhà xuất bản
DOC_TAI = {
    "AN": "https://goalkicker.com/AlgorithmsBook", "LP": "https://learncodethehardway.org/python/", "LC": "https://learncodethehardway.org/c/",
    "TC": "https://www.stroustrup.com/tour2.html", "LB": "https://www.wiley.com/en-us/Linux+Bible%2C+11th+Edition-p-9781394317462",
    "PP": "https://www.mheducation.com/highered/product/M9781260150537.html", "RZ": "https://www.mheducation.com/highered/product/M9780072524932.html",
    "RL": "https://www.cengage.com/c/fundamentals-of-logic-design-7e-roth/9781133628477/",
    "FD": "https://www2.mvcc.edu/users/faculty/jfiore/freebooks.html", "FA": "https://www2.mvcc.edu/users/faculty/jfiore/freebooks.html",
    "KD": "https://www.ibiblio.org/kuphaldt/electricCircuits/DC/index.html", "KS": "https://www.ibiblio.org/kuphaldt/electricCircuits/Semi/index.html",
    "ST": "https://www.st.com/resource/en/datasheet/stm32f103c8.pdf", "AT": "https://ww1.microchip.com/downloads/en/DeviceDoc/Atmel-7810-Automotive-Microcontrollers-ATmega328P_Datasheet.pdf",
    "EA": "https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf", "EB": "https://www.espressif.com/sites/default/files/documentation/esp32-c3_datasheet_en.pdf",
    "EC": "https://www.espressif.com/sites/default/files/documentation/esp32-c5_datasheet_en.pdf",
    "OW": "https://top10.owasp.org/2025/", "OA": "https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/",
    "NI": "https://pages.nist.gov/800-63-4/sp800-63b.html", "RF": "https://www.rfc-editor.org/rfc/rfc9700.html", "NQ": "https://csrc.nist.gov/pubs/ir/8547/final",
    "PG": "https://www.postgresql.org/docs/19/", "SQ": "https://www.sqlite.org/docs.html", "UL": "https://use-the-index-luke.com/",
    "GD": "https://git-scm.com/docs/gitdatamodel", "GM": "https://git-scm.com/docs", "PO": "https://git-scm.com/book/en/v2",
    "DK": "https://docs.docker.com/", "OI": "https://github.com/opencontainers/image-spec", "OS": "https://pages.cs.wisc.edu/~remzi/OSTEP/", "LK": "https://docs.kernel.org/scheduler/sched-eevdf.html",
}

TRANG_CHINH_THUC = [
    ("VS Code", "https://code.visualstudio.com/docs/setup/setup-overview"), ("MSYS2", "https://www.msys2.org/"),
    ("Python", "https://docs.python.org/3/using/index.html"), ("Rust", "https://rust-lang.org/tools/install/"), ("Miniconda", "https://www.anaconda.com/docs/getting-started/miniconda/install"),
    ("Homebrew", "https://brew.sh/"), ("STM32CubeMX", "https://www.st.com/en/development-tools/stm32cubemx.html"),
    ("ESP-IDF", "https://docs.espressif.com/projects/esp-idf/en/stable/esp32/get-started/index.html"),
    ("Driver CP210x", "https://www.silabs.com/developer-tools/usb-to-uart-bridge-vcp-drivers"), ("Driver CH340", "https://www.wch-ic.com/downloads/CH341SER_EXE.html"),
]

# Tài liệu làm dàn ý cho các bài trong bai_doc: (tên, tác giả và ghi chú, địa chỉ nếu có bản chính thức)
DAN_BAI = [
    ("Coding Interview University", "John Washam · giấy phép CC BY-SA 4.0", "https://github.com/jwasham/coding-interview-university"),
    ("laptrinhdientu.com", "Các bài viết về điện tử và lập trình nhúng", "https://www.laptrinhdientu.com/"),
    ("TheEmbeDEADInterview", "Bộ câu hỏi phỏng vấn kĩ sư nhúng", ""),
    ("TinyML", "Pete Warden, Daniel Situnayake · O'Reilly", "https://www.oreilly.com/library/view/tinyml/9781492052036/"),
    ("Machine Learning on Commodity Tiny Devices", "Song Guo, Qihua Zhou · CRC Press", ""),
    ("A White Paper on Neural Network Quantization", "Markus Nagel và cộng sự · Qualcomm AI Research", "https://arxiv.org/abs/2106.08295"),
]
