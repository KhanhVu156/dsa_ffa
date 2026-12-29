use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    for word in input.split_whitespace() {
        let back: String = word.chars().rev().collect();
        println!("{} {} {}", word.len(), word.chars().count(), back);
    }
}
