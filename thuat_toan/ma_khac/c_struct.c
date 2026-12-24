#include <stddef.h>
#include <stdio.h>

typedef struct {
    char ten[20];
    int tuoi;
    double cao;
} Nguoi;

void them_tuoi(Nguoi *p, int nam) {
    p->tuoi += nam;             // giống (*p).tuoi
}

struct ChuaSap { char a; int b; char c; double d; };
struct DaSap { double d; int b; char a; char c; };

int main(void) {
    Nguoi an = {.ten = "An", .tuoi = 20, .cao = 1.65};
    Nguoi ban_sao = an;         // gán struct là chép mọi trường
    them_tuoi(&an, 5);
    printf("%s %d %d\n", an.ten, an.tuoi, ban_sao.tuoi);

    printf("%zu %zu %zu %zu\n", offsetof(struct ChuaSap, a), offsetof(struct ChuaSap, b),
           offsetof(struct ChuaSap, c), offsetof(struct ChuaSap, d));
    printf("%zu %zu\n", sizeof(struct ChuaSap), sizeof(struct DaSap));
    return 0;
}
