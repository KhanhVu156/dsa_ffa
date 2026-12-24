#include <stdio.h>

const char *xep_loai(double diem) {
    if (diem < 0 || diem > 10) {
        return "Điểm sai";
    } else if (diem >= 8) {
        return "Loại giỏi";
    } else if (diem >= 6.5) {
        return "Loại khá";
    } else if (diem >= 5) {
        return "Loại trung bình";
    } else {
        return "Loại yếu";
    }
}

int main(void) {
    double diem[] = {9, 6.5, 4.9, 11, 5};
    for (int i = 0; i < 5; i++) {
        printf("%s\n", xep_loai(diem[i]));
    }
    return 0;
}
