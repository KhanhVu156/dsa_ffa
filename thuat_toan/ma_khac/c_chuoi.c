#include <stdio.h>
#include <string.h>

// Chép tối đa kich_thuoc - 1 ký tự và luôn kết thúc bằng '\0'
void chep_chuoi(char dich[], size_t kich_thuoc, const char nguon[]) {
    size_t i = 0;
    if (kich_thuoc == 0) {
        return;
    }
    while (i < kich_thuoc - 1 && nguon[i] != '\0') {
        dich[i] = nguon[i];
        i++;
    }
    dich[i] = '\0';
}

int main(void) {
    char nguon[] = "Xin chao";
    char dich[6];

    printf("%zu %zu\n", strlen(nguon), sizeof(nguon));      // sizeof tính cả '\0'
    chep_chuoi(dich, sizeof(dich), nguon);
    printf("%s %zu\n", dich, strlen(dich));

    // Thư viện chuẩn có sẵn cách làm tương tự
    snprintf(dich, sizeof(dich), "%s", "abc");
    printf("%s %d\n", dich, strcmp(dich, "abc") == 0);      // strcmp trả về 0 khi giống nhau
    return 0;
}
