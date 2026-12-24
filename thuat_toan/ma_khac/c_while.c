#include <stdio.h>

int main(void) {
    int n = 2024, tong = 0, nguoc = 0, vong = 0;

    while (n > 0) {
        int chu_so = n % 10;    // chữ số cuối
        tong += chu_so;
        nguoc = nguoc * 10 + chu_so;
        n /= 10;                // bỏ chữ số cuối
        vong++;
    }
    printf("%d %d %d\n", tong, nguoc, vong);

    // do ... while chạy thân vòng lặp trước rồi mới hỏi điều kiện
    int m = 0, so_chu_so = 0;
    do {
        so_chu_so++;
        m /= 10;
    } while (m > 0);
    printf("%d\n", so_chu_so);  // số 0 vẫn có 1 chữ số
    return 0;
}
