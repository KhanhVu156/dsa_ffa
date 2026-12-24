#include <stdio.h>

#define SUC_CHUA 8

// Trả về số phần tử mới, hoặc -1 nếu không chèn được
int chen(int o[], int n, int vi_tri, int x) {
    if (n == SUC_CHUA || vi_tri < 0 || vi_tri > n) {
        return -1;
    }
    for (int i = n; i > vi_tri; i--) {
        o[i] = o[i - 1];
    }
    o[vi_tri] = x;
    return n + 1;
}

int main(void) {
    int o[SUC_CHUA] = {10, 12, 13, 14, 20};     // các ô còn lại tự bằng 0
    int n = chen(o, 5, 1, 11);

    for (int i = 0; i < SUC_CHUA; i++) {
        printf("%d ", o[i]);
    }
    printf("\n%d\n", n);
    printf("%zu %zu\n", sizeof(o), sizeof(o) / sizeof(o[0]));
    printf("%d\n", (int)((char *)&o[3] - (char *)&o[0]));   // o[3] cách đầu mảng mấy byte
    return 0;
}
