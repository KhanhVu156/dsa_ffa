/* Khi học, hãy biên dịch: gcc -Wall -Wextra -g -fsanitize=address,undefined c_phong_thu.c */
#include <assert.h>
#include <limits.h>
#include <stdio.h>

enum { OK = 0, TRAN_SO = -1, MANG_RONG = -2 };

int cong_an_toan(int a, int b, int *tong) {
    assert(tong != NULL);           // lỗi của người viết mã: dừng ngay
    if (b > 0 && a > INT_MAX - b) {
        return TRAN_SO;             // kiểm tra trước khi cộng
    }
    if (b < 0 && a < INT_MIN - b) {
        return TRAN_SO;
    }
    *tong = a + b;
    return OK;
}

int trung_binh(const int a[], int n, double *kq) {
    int tong = 0;
    if (n == 0) {
        return MANG_RONG;           // lỗi của dữ liệu: báo cho bên gọi
    }
    for (int i = 0; i < n; i++) {
        int loi = cong_an_toan(tong, a[i], &tong);
        if (loi != OK) {
            return loi;
        }
    }
    *kq = (double)tong / n;
    return OK;
}

int main(void) {
    int lon[] = {2000000000, 100000000, 50000000}, nho[] = {1, 2, 6};
    double tb = 0;

    printf("%d\n", trung_binh(lon, 3, &tb));
    printf("%d\n", trung_binh(lon, 0, &tb));
    int loi = trung_binh(nho, 3, &tb);      // gọi riêng: C không quy định thứ tự tính các đối số
    printf("%d %.1f\n", loi, tb);
    return 0;
}
