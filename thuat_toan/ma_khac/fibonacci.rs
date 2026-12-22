fn fib_lap(n: usize) -> u64 {
    let (mut a, mut b) = (0, 1);
    for _ in 0..n {
        (a, b) = (b, a + b);
    }
    a
}

fn fib_de_quy(n: usize, so_loi_goi: &mut u64) -> u64 {
    *so_loi_goi += 1;
    if n <= 2 {
        return 1;
    }
    fib_de_quy(n - 1, so_loi_goi) + fib_de_quy(n - 2, so_loi_goi)
}

fn fib_ghi_nho(n: usize, nho: &mut [u64]) -> u64 {
    if n <= 2 {
        return 1;
    }
    if nho[n] == 0 {
        nho[n] = fib_ghi_nho(n - 1, nho) + fib_ghi_nho(n - 2, nho);
    }
    nho[n]
}

fn main() {
    let n = 20;
    let mut so_loi_goi = 0;
    let mut nho = vec![0; n + 1];
    println!("{}", fib_lap(n));
    let f = fib_de_quy(n, &mut so_loi_goi);
    println!("{} {}", f, so_loi_goi);
    println!("{}", fib_ghi_nho(n, &mut nho));
}
