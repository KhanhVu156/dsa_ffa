#include <iomanip>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

struct SinhVien {
    string ma, ten;
    double diem;
};

bool truoc(const SinhVien& a, const SinhVien& b) {
    if (a.diem != b.diem) return a.diem > b.diem;
    return a.ten < b.ten;
}

void sap_xep_sinh_vien(vector<SinhVien>& ds) {
    for (int i = 1; i < (int)ds.size(); i++) {
        SinhVien x = ds[i];
        int j = i - 1;
        while (j >= 0 && truoc(x, ds[j])) {
            ds[j + 1] = ds[j];
            j--;
        }
        ds[j + 1] = x;
    }
}

int main() {
    vector<SinhVien> ds = {
        {"SV1", "An", 8}, {"SV2", "Bình", 9}, {"SV3", "Chi", 8}, {"SV4", "Dũng", 7.5}, {"SV5", "Anh", 8}};
    sap_xep_sinh_vien(ds);
    cout << fixed << setprecision(1);
    for (auto& s : ds) cout << s.ma << " " << s.ten << " " << s.diem << "\n";
}
