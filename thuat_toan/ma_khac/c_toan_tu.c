#include <stdio.h>

int main(void) {
    int a = -29, b = 5;

    printf("%d %d\n", a / b, a % b);              // chia nguyên: bỏ phần lẻ
    printf("%.1f\n", (double)a / b);              // đổi kiểu trước khi chia
    printf("%d %d %d\n", a & b, a | b, a ^ b);    // từng bit
    printf("%d %d %d\n", a && b, a || 0, !a);     // đúng là 1, sai là 0
    printf("%d %d\n", a > b, a == b);             // so sánh cũng cho 0 hoặc 1

    a += 4;     // giống a = a + 4
    b++;        // giống b = b + 1
    printf("%d %d\n", a, b);
    return 0;
}
