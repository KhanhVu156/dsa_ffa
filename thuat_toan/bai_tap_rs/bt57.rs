use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let n: u64 = input.trim().parse().unwrap();
    println!("{}", n.count_ones() % 2);
}
