#include <stdio.h>

// Nguyên mẫu: báo trước cho trình biên dịch, thân hàm viết ở dưới
void doi_cho(int *p, int *q);

int thu_sua(int x) {
    x = x + 100;        // chỉ sửa bản sao
    return x;
}

int main(void) {
    int a = 3, b = 7;

    int kq = thu_sua(a);
    printf("%d %d\n", a, kq);       // a vẫn như cũ

    doi_cho(&a, &b);                // đưa địa chỉ của a và b
    printf("%d %d\n", a, b);
    return 0;
}

void doi_cho(int *p, int *q) {
    int tam = *p;
    *p = *q;
    *q = tam;
}
