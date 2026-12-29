use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    for line in input.lines() {
        let words: Vec<&str> = line.split_whitespace().collect();
        if let [first, middle @ .., last] = &words[..] {
            let short: String = middle.iter().map(|w| format!(" {}.", &w[..1])).collect();
            println!("{last}, {first}{short}");
        }
    }
}
