use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().skip(1).map(|x| x.parse().unwrap()).collect();
    // Replace each 0 by an iterator chain.
    let squares: i64 = 0;
    let negative: usize = 0;
    let gap: u64 = 0;
    println!("{squares} {negative} {gap}");
}
