#include <iostream>
#include <memory>
#include <vector>

struct Hinh {
    virtual double dien_tich() const = 0;       // thuần ảo: lớp con phải viết
    virtual const char* ten() const { return "hinh"; }
    const char* loai() const { return "Hinh"; } // không ảo: chọn theo kiểu của con trỏ
    virtual ~Hinh() = default;                  // xoá qua con trỏ lớp cha thì hàm huỷ phải ảo
};

struct Vuong : Hinh {
    double a;
    explicit Vuong(double a) : a(a) {}
    double dien_tich() const override { return a * a; }
    const char* ten() const override { return "vuong"; }
    // const char* ten() override { ... }       // thiếu const: nhờ override mà trình biên dịch báo lỗi
};

struct Tron : Hinh {
    double r;
    explicit Tron(double r) : r(r) {}
    double dien_tich() const override { return 3 * r * r; }
    const char* loai() const { return "Tron"; } // chỉ che tên, không ghi đè
};

int main() {
    std::vector<std::unique_ptr<Hinh>> ds;
    ds.push_back(std::make_unique<Vuong>(3));
    ds.push_back(std::make_unique<Tron>(2));
    for (const auto& h : ds) std::cout << h->ten() << ' ' << h->dien_tich() << ' ' << h->loai() << '\n';
}
