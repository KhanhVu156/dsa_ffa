/* Biên dịch: gcc -Wall -g c_printf.c -o c_printf
   Chạy:      ./c_printf */
#include <stdio.h>

int main(void) {
    char ten[] = "An";
    int tuoi = 20;
    double cao = 1.65;

    printf("Toi la %s, %d tuoi, cao %f m\n", ten, tuoi, cao);

    // Chỉnh cách in: .2 là 2 chữ số sau dấu chấm, 5 là độ rộng tối thiểu
    printf("[%.2f] [%5d] [%-5d]\n", cao, tuoi, tuoi);

    return 0;   // 0 báo cho hệ điều hành biết chương trình chạy tốt
}
