fn la_nguyen_to(n: u64) -> (bool, u64) {
    if n < 2 {
        return (false, 0);
    }
    if n % 2 == 0 {
        return (n == 2, 1);
    }
    let (mut d, mut so_phep_chia) = (3, 1);
    while d * d <= n {
        so_phep_chia += 1;
        if n % d == 0 {
            return (false, so_phep_chia);
        }
        d += 2;
    }
    (true, so_phep_chia)
}

fn main() {
    let (nguyen_to, so_phep_chia) = la_nguyen_to(1_000_000_007);
    println!("{} {}", nguyen_to as u8, so_phep_chia);
}
