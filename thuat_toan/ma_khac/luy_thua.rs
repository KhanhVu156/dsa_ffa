fn luy_thua_nhanh(a: i64, n: u32, so_nhan: &mut u32) -> i64 {
    match n {
        0 => 1,
        _ => {
            let t = luy_thua_nhanh(a, n / 2, so_nhan);
            *so_nhan += 1;
            if n % 2 == 1 {
                *so_nhan += 1;
                t * t * a
            } else {
                t * t
            }
        }
    }
}

fn main() {
    let mut so_nhan = 0;
    let v = luy_thua_nhanh(2, 10, &mut so_nhan);
    println!("{} {}", v, so_nhan);
}
