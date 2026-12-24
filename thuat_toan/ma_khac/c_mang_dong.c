#include <stdio.h>
#include <stdlib.h>

typedef struct {
    int *o;
    int so, suc_chua;
} MangDong;

// Trả về 0 nếu thành công, -1 nếu hết bộ nhớ
int them(MangDong *d, int x) {
    if (d->so == d->suc_chua) {
        int moi = d->suc_chua == 0 ? 1 : d->suc_chua * 2;
        int *tam = realloc(d->o, moi * sizeof(int));    // xin vùng lớn hơn và chép sang
        if (tam == NULL) {
            return -1;                                  // vùng cũ vẫn còn nguyên
        }
        d->o = tam;
        d->suc_chua = moi;
    }
    d->o[d->so] = x;
    d->so++;
    return 0;
}

int main(void) {
    MangDong d = {NULL, 0, 0};
    for (int x = 1; x <= 20; x++) {
        if (them(&d, x) != 0) {
            free(d.o);
            return 1;
        }
    }
    printf("%d %d %d\n", d.so, d.suc_chua, d.o[d.so - 1]);
    free(d.o);
    return 0;
}
