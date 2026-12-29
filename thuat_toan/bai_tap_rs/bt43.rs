use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let n: u32 = input.trim().parse().unwrap();
    let (a, _) = (0..n).fold((0u64, 1u64), |(a, b), _| (b, a + b));
    println!("{a}");
}
