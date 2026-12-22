#include <algorithm>
#include <iostream>
#include <thread>
#include <vector>
using namespace std;

using MaTran = vector<vector<int>>;

MaTran nhan_ma_tran_da_luong(const MaTran& A, const MaTran& B, int so_luong) {
    int n = A.size(), m = B[0].size();
    MaTran C(n, vector<int>(m, 0));
    vector<thread> luong;
    for (int t = 0; t < so_luong; t++)
        luong.emplace_back([&, t] {
            for (int i = t; i < n; i += so_luong)
                for (int j = 0; j < m; j++)
                    for (size_t k = 0; k < B.size(); k++) C[i][j] += A[i][k] * B[k][j];
        });
    for (auto& l : luong) l.join();
    return C;
}

void sap_xep_tron_da_luong(vector<int>& a, int lo, int hi, int sau) {
    if (hi - lo <= 1) return;
    int giua = (lo + hi) / 2;
    if (sau > 0) {
        thread trai([&] { sap_xep_tron_da_luong(a, lo, giua, sau - 1); });
        sap_xep_tron_da_luong(a, giua, hi, sau - 1);
        trai.join();
    } else {
        sap_xep_tron_da_luong(a, lo, giua, 0);
        sap_xep_tron_da_luong(a, giua, hi, 0);
    }
    inplace_merge(a.begin() + lo, a.begin() + giua, a.begin() + hi);
}

int main() {
    const int n = 60;
    MaTran A(n, vector<int>(n)), B = A;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            A[i][j] = (i * j + i) % 10;
            B[i][j] = (i + 2 * j) % 10;
        }
    MaTran C = nhan_ma_tran_da_luong(A, B, 4);
    long long tong = 0;
    for (auto& hang : C)
        for (int x : hang) tong += x;
    cout << tong << "\n";
    for (int j = 0; j < 5; j++) cout << C[n - 1][j] << " ";
    cout << "\n";

    vector<int> a;
    for (int i = 0; i < 1000; i++) a.push_back(i * 7919 % 1009);
    sap_xep_tron_da_luong(a, 0, a.size(), 2);
    for (int i = 0; i < 1000; i += 100) cout << a[i] << " ";
    cout << "\n";
}
