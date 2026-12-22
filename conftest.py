import os
import tempfile

os.environ["DATABASE"] = os.path.join(tempfile.mkdtemp(), "history.db")    # không ghi vào lịch sử thật

import tinh_toan  # noqa: E402

tinh_toan.BAT = False       # các ca thường chạy thẳng; tests/test_chiu_tai.py tự bật tiến trình con và giới hạn
