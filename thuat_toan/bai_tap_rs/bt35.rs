use std::io;

fn is_prime(n: u64) -> bool {
    n > 1 && (2..=n.isqrt()).all(|i| n % i != 0)
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let n: u64 = input.trim().parse().unwrap();
    if is_prime(n) {
        println!("YES");
    } else {
        println!("NO {}", (2..n).rev().find(|&m| is_prime(m)).unwrap());
    }
}
