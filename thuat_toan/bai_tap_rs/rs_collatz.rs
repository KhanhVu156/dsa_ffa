use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut n: u64 = input.trim().parse().unwrap();
    let mut steps = 0;
    let mut top = n;
    while n != 1 {
        n = if n % 2 == 0 { n / 2 } else { 3 * n + 1 };
        steps += 1;
        top = top.max(n);
    }
    println!("{steps} {top}");
}
