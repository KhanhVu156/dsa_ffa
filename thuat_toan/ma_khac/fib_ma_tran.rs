type MaTran = [[u64; 2]; 2];

fn nhan(x: &MaTran, y: &MaTran) -> MaTran {
    let mut z = [[0u64; 2]; 2];
    for i in 0..2 {
        for j in 0..2 {
            for k in 0..2 {
                z[i][j] = z[i][j].wrapping_add(x[i][k].wrapping_mul(y[k][j]));
            }
        }
    }
    z
}

fn fib_ma_tran(mut n: u32) -> u64 {
    let (mut kq, mut a) = ([[1, 0], [0, 1]], [[1, 1], [1, 0]]);
    while n > 0 {
        if n % 2 == 1 {
            kq = nhan(&kq, &a);
        }
        a = nhan(&a, &a);
        n /= 2;
    }
    kq[0][1]
}

fn main() {
    println!("{}", fib_ma_tran(90));
}
