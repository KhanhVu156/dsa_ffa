#include <stdint.h>
#include <stdio.h>

int main(void) {
    int x = 300;

    // Đổi kiểu tường minh: phần không vừa bị bỏ
    printf("%d\n", (int8_t)x);
    printf("%d\n", (uint8_t)x);
    printf("%d\n", (int16_t)x);
    printf("%d\n", x);

    // Hỏi máy xem mỗi kiểu chiếm bao nhiêu byte
    printf("%zu %zu %zu %zu\n", sizeof(char), sizeof(short), sizeof(int), sizeof(double));

    // Ký tự cũng là số nguyên
    char chu = 'A';
    printf("%c %d %c\n", chu, chu, chu + 1);
    return 0;
}
