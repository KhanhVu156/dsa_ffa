use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    println!("{}", u64::from_str_radix(input.trim(), 16).unwrap());
}
