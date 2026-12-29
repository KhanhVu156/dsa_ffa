use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let h: u64 = input.trim().parse().unwrap();
    println!("{} {} {}", h / 168, h % 168 / 24, h % 24);
}
