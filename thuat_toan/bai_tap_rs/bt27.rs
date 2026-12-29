use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut n: u64 = input.trim().parse().unwrap();
    let mut factors = Vec::new();
    let mut i = 2;
    while i * i <= n {
        while n.is_multiple_of(i) {
            factors.push(i.to_string());
            n /= i;
        }
        i += 1;
    }
    if n > 1 {
        factors.push(n.to_string());
    }
    println!("{}", factors.join(" * "));
}
