use std::io;

// Returns the next number of the sequence.
fn next(n: u64) -> u64 {
    todo!()
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut n: u64 = input.trim().parse().unwrap();
    let mut steps = 0;
    // Count the steps and remember the largest number.
    n = next(n);
    println!("{steps} {n}");
}
