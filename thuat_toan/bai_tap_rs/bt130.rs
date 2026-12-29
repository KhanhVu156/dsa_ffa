use std::io;

fn matches(pattern: &str, word: &str) -> bool {
    match pattern.split_at_checked(1) {
        None => word.is_empty(),
        Some(("*", rest)) => (0..=word.len()).any(|i| matches(rest, &word[i..])),
        Some((c, rest)) => word.strip_prefix(c).is_some_and(|w| matches(rest, w)),
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let (pattern, words) = input.split_once('\n').unwrap();
    let found: Vec<&str> = words.split_whitespace().filter(|w| matches(pattern.trim(), w)).collect();
    println!("{}", if found.is_empty() { "KHONG CO".into() } else { found.join(" ") });
}
