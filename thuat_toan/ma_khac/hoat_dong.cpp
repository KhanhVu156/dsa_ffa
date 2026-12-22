#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

struct HoatDong {
    int bat_dau, ket_thuc;
};

vector<HoatDong> chon_hoat_dong(vector<HoatDong> hd) {
    stable_sort(hd.begin(), hd.end(), [](auto& a, auto& b) { return a.ket_thuc < b.ket_thuc; });
    vector<HoatDong> chon;
    int ranh_tu = 0;
    for (auto& h : hd)
        if (h.bat_dau >= ranh_tu) {
            chon.push_back(h);
            ranh_tu = h.ket_thuc;
        }
    return chon;
}

int main() {
    vector<HoatDong> hd = {{1, 4},  {3, 5},  {0, 6},  {5, 7},  {3, 9},  {5, 9},
                           {6, 10}, {8, 11}, {8, 12}, {2, 14}, {12, 16}};
    for (auto& h : chon_hoat_dong(hd)) cout << h.bat_dau << " " << h.ket_thuc << "\n";
}
