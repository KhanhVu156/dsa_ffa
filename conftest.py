import os
import tempfile

os.environ["DATABASE"] = os.path.join(tempfile.mkdtemp(), "history.db")    # không ghi vào lịch sử thật
for _ten in ("DATABASE_URL", "BREVO_API_KEY"):        # .env của máy không được làm test chạm tới tài khoản thật
    os.environ[_ten] = os.environ.get("TEST_" + _ten, "")

import tinh_toan  # noqa: E402

tinh_toan.BAT = False       # các ca thường chạy thẳng; tests/test_chiu_tai.py tự bật tiến trình con và giới hạn
