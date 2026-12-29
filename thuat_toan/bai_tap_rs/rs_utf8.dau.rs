use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    for word in input.split_whitespace() {
        // bytes, chars, reversed word
        println!("{} {}", word.len(), word);
    }
}
