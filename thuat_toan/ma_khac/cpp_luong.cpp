#include <atomic>
#include <iostream>
#include <mutex>
#include <thread>

int main() {
    const int N = 100000;
    std::atomic<int> nguyen_tu{0};
    int co_khoa = 0;
    std::mutex m;
    // Dùng int thường mà không khoá là tranh chấp dữ liệu: hành vi không xác định, kết quả thường nhỏ hơn 2N.

    auto viec = [&] {
        for (int i = 0; i < N; ++i) {
            ++nguyen_tu;                            // đọc, cộng, ghi thành một bước không thể chen
            std::scoped_lock khoa(m);               // hàm huỷ tự mở khoá
            ++co_khoa;
        }
    };
    std::thread t1(viec), t2(viec);
    t1.join();                                      // quên join thì chương trình bị dừng đột ngột
    t2.join();
    std::cout << nguyen_tu << ' ' << co_khoa << '\n';
}
