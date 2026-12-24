#include <stdio.h>

int main(void) {
    int hang = 4, cot = 5;

    for (int i = 1; i <= hang; i++) {
        for (int j = 1; j <= cot; j++) {
            printf("%4d", i * j);       // %4d: canh phải trong 4 cột
        }
        printf("\n");
    }

    for (int i = 1; i <= hang; i++) {
        for (int j = 1; j <= i; j++) {
            printf("*");
        }
        printf("\n");
    }
    return 0;
}
