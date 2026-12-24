/* Hãy thử: ./c_doi_so An "Tran Binh" 20 */
#include <stdio.h>
#include <stdlib.h>

void in_doi_so(int argc, char *argv[]) {
    printf("%d\n", argc);
    for (int i = 0; i < argc; i++) {
        printf("%s\n", argv[i]);
    }
}

int main(int argc, char *argv[]) {
    // Không có đối số thì dùng dữ liệu mẫu
    char *mau[] = {"./chao", "An", "Tran Binh", "20", NULL};
    if (argc < 2) {
        argc = 4;
        argv = mau;
    }
    in_doi_so(argc, argv);

    // Đối số luôn là chuỗi: muốn cộng phải đổi sang số
    long so = strtol(argv[argc - 1], NULL, 10);
    printf("%ld\n", so + 1);
    return 0;
}
