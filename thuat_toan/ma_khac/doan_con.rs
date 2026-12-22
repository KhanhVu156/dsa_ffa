fn doan_con_cach1(a: &[i32]) -> i32 {
    let mut best = a[0];
    for i in 0..a.len() {
        for j in i..a.len() {
            let tong: i32 = a[i..=j].iter().sum();
            best = best.max(tong);
        }
    }
    best
}

fn doan_con_cach2(a: &[i32]) -> i32 {
    let mut best = a[0];
    for i in 0..a.len() {
        let mut tong = 0;
        for j in i..a.len() {
            tong += a[j];
            best = best.max(tong);
        }
    }
    best
}

fn kadane(a: &[i32]) -> (i32, usize, usize) {
    let mut best = (a[0], 0, 0);
    let (mut cur, mut dau) = (a[0], 0);
    for i in 1..a.len() {
        if cur > 0 {
            cur += a[i];
        } else {
            cur = a[i];
            dau = i;
        }
        if cur > best.0 {
            best = (cur, dau, i);
        }
    }
    best
}

fn main() {
    let a = [-2, 3, -1, 4, -5, 2];
    let (tong, dau, cuoi) = kadane(&a);
    println!("{} {} {}", doan_con_cach1(&a), doan_con_cach2(&a), tong);
    println!("{} {}", dau, cuoi);
}
