use std::io;

fn is_prime(n: u64) -> bool {
    n > 1 && (2..=n.isqrt()).all(|i| n % i != 0)
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let n: u64 = input.trim().parse().unwrap();
    for p in (2..n).filter(|&p| is_prime(p)) {
        for q in (p..n).filter(|&q| is_prime(q)) {
            if p + 2 * q > n {
                break;
            }
            let r = n - p - q;
            if is_prime(r) {
                return println!("{p} {q} {r}");
            }
        }
    }
}
