use std::collections::HashSet;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let sets: Vec<HashSet<char>> = input.split_whitespace().map(|w| w.chars().collect()).collect();
    println!("{}", if sets[0] == sets[1] { "YES" } else { "NO" });
}
