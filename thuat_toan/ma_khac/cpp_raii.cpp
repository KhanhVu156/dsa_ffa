#include <iostream>
#include <stdexcept>
#include <string>
#include <utility>

struct VatCanDon {                  // giữ tài nguyên trong hàm tạo, trả lại trong hàm huỷ
    std::string ten;
    explicit VatCanDon(std::string t) : ten(std::move(t)) { std::cout << "tao " << ten << '\n'; }
    ~VatCanDon() { std::cout << "huy " << ten << '\n'; }
    VatCanDon(const VatCanDon&) = delete;
    VatCanDon& operator=(const VatCanDon&) = delete;
};

void chay(bool co_loi) {
    VatCanDon a("a"), b("b");
    { VatCanDon c("c"); }           // c bị huỷ ngay tại dấu }
    VatCanDon d("d");
    if (co_loi) throw std::runtime_error("loi");
    VatCanDon e("e");
}

int main() {
    try {
        chay(true);
    } catch (const std::exception& loi) {       // tới được đây thì d, b, a đã huỷ xong
        std::cout << "bat duoc " << loi.what() << '\n';
    }
}
