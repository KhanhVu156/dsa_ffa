fn luy_thua_mod(a: u64, n: u64, m: u64) -> u64 {
    if n == 0 {
        return 1 % m;
    }
    let mut t = luy_thua_mod(a, n / 2, m);
    t = t * t % m;
    if n % 2 == 1 {
        t = t * (a % m) % m;
    }
    t
}

fn main() {
    println!("{}", luy_thua_mod(3, 45, 1_000_000_007));
}
