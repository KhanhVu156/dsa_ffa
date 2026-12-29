use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let words: Vec<&str> = input.split_whitespace().collect();
    let longest = words.iter().map(|w| w.len()).max().unwrap();
    let found: Vec<&str> = words.into_iter().filter(|w| w.len() == longest).collect();
    println!("{longest}\n{}", found.join(" "));
}
