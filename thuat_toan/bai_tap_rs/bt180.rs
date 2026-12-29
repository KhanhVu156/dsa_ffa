use std::collections::HashMap;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let text = input.trim_end_matches('\n').to_lowercase();
    let words: Vec<&str> = text.split(|c: char| !c.is_ascii_alphabetic()).filter(|w| !w.is_empty()).collect();
    println!("{} {}", text.lines().count(), words.len());
    let mut count = HashMap::new();
    for w in &words {
        *count.entry(w).or_insert(0) += 1;
    }
    for w in &words {
        if let Some(n) = count.remove(w) {
            println!("{w} {n}");
        }
    }
}
