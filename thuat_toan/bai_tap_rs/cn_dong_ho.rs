use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let s: u32 = input.trim().parse().unwrap();
    println!("{}:{:02}:{:02}", s / 3600, s % 3600 / 60, s % 60);
}
