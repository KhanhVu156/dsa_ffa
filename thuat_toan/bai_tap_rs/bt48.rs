use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let n: u64 = input.trim().parse().unwrap();
    let k = n.trailing_zeros();
    println!("{} {}", n >> k, 1u64 << k);
}
