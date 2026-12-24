#include <errno.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// Trả về 0 nếu dòng là một số int hợp lệ và ghi số đó vào *kq, ngược lại trả về -1
int doc_so_nguyen(const char *dong, int *kq) {
    char *het;
    errno = 0;
    long v = strtol(dong, &het, 10);
    if (het == dong || *het != '\0') {
        return -1;                              // không có chữ số, hoặc còn ký tự thừa
    }
    if (errno == ERANGE || v < INT_MIN || v > INT_MAX) {
        return -1;                              // quá lớn hoặc quá nhỏ
    }
    *kq = (int)v;
    return 0;
}

int main(void) {
    FILE *tep = tmpfile();                      // tệp tạm; tệp thường thì dùng fopen("ten.txt", "r")
    if (tep == NULL) {
        perror("Không mở được tệp");
        return 1;
    }
    fputs("42\n -7\n12abc\nhello\n99999999999\n", tep);
    rewind(tep);

    char dong[100];
    while (fgets(dong, sizeof(dong), tep) != NULL) {    // đổi tep thành stdin để đọc bàn phím
        dong[strcspn(dong, "\n")] = '\0';               // bỏ ký tự xuống dòng
        int so;
        if (doc_so_nguyen(dong, &so) == 0) {
            printf("%d\n", so);
        } else {
            printf("sai\n");
        }
    }
    fclose(tep);
    return 0;
}
