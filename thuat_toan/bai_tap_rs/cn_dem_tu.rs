use std::cmp::Reverse;
use std::collections::HashMap;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap().to_lowercase();
    let mut count = HashMap::new();
    for word in input.split_whitespace() {
        *count.entry(word).or_insert(0) += 1;
    }
    let mut words: Vec<_> = count.into_iter().collect();
    words.sort_by_key(|&(word, n)| (Reverse(n), word));
    for (word, n) in words {
        println!("{word} {n}");
    }
}
