#include <stdio.h>

// static ở ngoài hàm: chỉ tệp này thấy được
static int so_lan_goi = 0;

long long giai_thua(int n) {
    so_lan_goi++;
    if (n <= 1) {
        return 1;
    }
    return n * giai_thua(n - 1);    // mỗi lời gọi có biến n riêng
}

int dem(void) {
    static int lan = 0;             // chỉ khởi tạo một lần, giữ giá trị giữa các lời gọi
    lan++;
    return lan;
}

int main(void) {
    printf("%lld\n", giai_thua(5));
    printf("%d\n", so_lan_goi);
    giai_thua(5);
    printf("%d\n", so_lan_goi);

    dem();
    dem();
    printf("%d\n", dem());

    int x = 1;
    {
        int x = 2;                  // biến khác, che biến x bên ngoài
        printf("%d ", x);
    }
    printf("%d\n", x);
    return 0;
}
