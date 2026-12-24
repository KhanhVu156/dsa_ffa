#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// Trả về một mảng mới trên heap; bên gọi phải free
int *tao_binh_phuong(int n) {
    int *a = malloc(n * sizeof(int));
    if (a == NULL) {
        return NULL;            // hết bộ nhớ
    }
    for (int i = 0; i < n; i++) {
        a[i] = i * i;
    }
    return a;
}

char *noi_chuoi(const char *a, const char *b) {
    size_t can = strlen(a) + strlen(b) + 1;     // + 1 cho '\0'
    char *kq = malloc(can);
    if (kq != NULL) {
        snprintf(kq, can, "%s%s", a, b);
    }
    return kq;
}

int main(void) {
    int *a = tao_binh_phuong(5);
    char *s = noi_chuoi("bo", "nho");
    if (a == NULL || s == NULL) {
        free(a);                // free(NULL) không làm gì, nên gọi vẫn an toàn
        free(s);
        return 1;
    }

    for (int i = 0; i < 5; i++) {
        printf("%d ", a[i]);
    }
    printf("\n%s\n", s);

    free(a);                    // mỗi malloc có đúng một free
    free(s);
    a = NULL;                   // tránh vô tình dùng lại
    return 0;
}
