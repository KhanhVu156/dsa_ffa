use std::io;

fn total(words: Vec<String>) -> usize {
    words.iter().map(|w| w.len()).sum()
}

fn longest(words: Vec<String>) -> String {
    let mut best = words[0].clone();
    for w in words {
        if w.len() > best.len() {
            best = w;
        }
    }
    best
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let words: Vec<String> = input.split_whitespace().map(String::from).collect();
    println!("{}", total(words));
    println!("{}", longest(words));
}
