#include <stdio.h>

void chon_mon(int chon) {
    switch (chon) {
        case 1:
            printf("Pha trà\n");
            break;
        case 2:
            printf("Pha cà phê\n");     // cố ý không có break
            /* fall through */
        case 3:
            printf("Rót nước cam\n");
            break;
        default:
            printf("Báo không có món này\n");
    }
}

int main(void) {
    for (int chon = 1; chon <= 4; chon++) {
        chon_mon(chon);
    }
    return 0;
}
