#include <stdio.h>
#include <stdlib.h>

typedef int (*SoSanh)(int a, int b);    // SoSanh: con trỏ tới hàm nhận hai int, trả về int

int tang(int a, int b) { return a - b; }
int giam(int a, int b) { return b - a; }
int theo_hang_don_vi(int a, int b) { return a % 10 - b % 10; }

void sap_xep(int a[], int n, SoSanh so_sanh) {
    for (int i = n - 1; i > 0; i--) {
        for (int j = 0; j < i; j++) {
            if (so_sanh(a[j], a[j + 1]) > 0) {
                int tam = a[j];
                a[j] = a[j + 1];
                a[j + 1] = tam;
            }
        }
    }
}

// qsort của thư viện chuẩn đưa địa chỉ của hai phần tử
int tang_cho_qsort(const void *x, const void *y) {
    int a = *(const int *)x, b = *(const int *)y;
    return (a > b) - (a < b);
}

void in_mang(const int a[], int n) {
    for (int i = 0; i < n; i++) {
        printf("%d ", a[i]);
    }
    printf("\n");
}

int main(void) {
    SoSanh cach[] = {tang, giam, theo_hang_don_vi};
    for (int k = 0; k < 3; k++) {
        int a[] = {41, 17, 30, 25, 8, 72};
        sap_xep(a, 6, cach[k]);
        in_mang(a, 6);
    }
    int b[] = {41, 17, 30, 25, 8, 72};
    qsort(b, 6, sizeof(int), tang_cho_qsort);
    in_mang(b, 6);
    return 0;
}
