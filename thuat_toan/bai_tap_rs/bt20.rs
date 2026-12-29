use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let kw: u64 = input.trim().parse().unwrap();
    let above = |limit: u64| kw.saturating_sub(limit);
    println!("{}", kw * 500 + above(100) * 300 + above(250) * 200 + above(350) * 500);
}
