#include <algorithm>
#include <cstdio>
#include <functional>
#include <queue>
#include <vector>
using namespace std;

double mo_phong_hang_doi(int so_may, const vector<double>& den, const vector<double>& xu_ly) {
    priority_queue<double, vector<double>, greater<double>> ranh_luc;
    for (int i = 0; i < so_may; i++) ranh_luc.push(0);
    double tong_cho = 0;
    for (size_t i = 0; i < den.size(); i++) {
        double bat_dau = max(den[i], ranh_luc.top());
        ranh_luc.pop();
        tong_cho += bat_dau - den[i];
        ranh_luc.push(bat_dau + xu_ly[i]);
    }
    return tong_cho / den.size();
}

int main() {
    const double mau[] = {2.0, 3.0, 1.0, 4.0, 2.5};
    vector<double> den, xu_ly;
    for (int i = 0; i < 20; i++) {
        den.push_back(i);
        xu_ly.push_back(mau[i % 5]);
    }
    for (int so_may : {2, 3, 4}) printf("%.2f ", mo_phong_hang_doi(so_may, den, xu_ly));
    printf("\n");
}
