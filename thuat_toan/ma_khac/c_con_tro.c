#include <stdio.h>

int tong(const int *dau, int n) {
    int t = 0;
    for (const int *p = dau; p != dau + n; p++) {
        t += *p;
    }
    return t;
}

void dao(int *p, int *q) {
    while (p < q) {
        int tam = *p;
        *p = *q;
        *q = tam;
        p++;
        q--;
    }
}

int main(void) {
    int a[] = {23, 43, 12, 89, 2};
    int n = sizeof(a) / sizeof(a[0]);
    int *p = a;                                 // giống &a[0]

    printf("%d\n", tong(a, n));
    printf("%d %d %d\n", *p, *(p + 2), p[2]);   // hai cách viết cùng một ô
    dao(a, a + n - 1);
    for (int i = 0; i < n; i++) {
        printf("%d ", a[i]);
    }
    printf("\n%d\n", (int)(&a[4] - p));         // hiệu hai con trỏ: số phần tử
    return 0;
}
