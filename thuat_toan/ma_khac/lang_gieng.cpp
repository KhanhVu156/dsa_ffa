#include <cmath>
#include <cstdio>
#include <string>
#include <vector>
using namespace std;

struct Mau {
    double dai, rong;
    string nhan;
};

double khoang_cach(double x1, double y1, double x2, double y2) {
    return sqrt((x1 - x2) * (x1 - x2) + (y1 - y2) * (y1 - y2));
}

string phan_loai_1nn(double dai, double rong, const vector<Mau>& du_lieu, double& kc_nho_nhat) {
    string ket_qua;
    kc_nho_nhat = INFINITY;
    for (const Mau& m : du_lieu) {
        double kc = khoang_cach(dai, rong, m.dai, m.rong);
        if (kc < kc_nho_nhat) {
            kc_nho_nhat = kc;
            ket_qua = m.nhan;
        }
    }
    return ket_qua;
}

int main() {
    vector<Mau> du_lieu = {
        {1.4, 0.2, "Setosa"},     {1.3, 0.2, "Setosa"},     {1.5, 0.2, "Setosa"},
        {4.7, 1.4, "Versicolor"}, {4.5, 1.5, "Versicolor"}, {4.9, 1.5, "Versicolor"},
        {6.0, 2.5, "Virginica"},  {5.8, 2.2, "Virginica"},  {6.3, 1.8, "Virginica"}};
    double kc;
    string nhan = phan_loai_1nn(4.8, 1.4, du_lieu, kc);
    printf("%s %.3f\n", nhan.c_str(), kc);
}
