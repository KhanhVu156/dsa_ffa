use std::io;

fn hanoi(n: u32, from: u8, to: u8, via: u8) {
    if n > 0 {
        hanoi(n - 1, from, via, to);
        println!("{n} {from} {to}");
        hanoi(n - 1, via, to, from);
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    hanoi(input.trim().parse().unwrap(), 1, 3, 2);
}
