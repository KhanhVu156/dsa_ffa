use std::io;

fn matches(pattern: &str, text: &str) -> bool {
    let Some((head, tail)) = pattern.split_once('*') else {
        return pattern == text;
    };
    let Some(rest) = text.strip_prefix(head) else {
        return false;
    };
    // A star stands for any number of characters, also none.
    (0..=rest.len()).any(|i| matches(tail, &rest[i..]))
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut it = input.split_whitespace();
    let n: usize = it.next().unwrap().parse().unwrap();
    let words: Vec<&str> = it.collect();
    let (rules, asked) = words.split_at(3 * n);
    for q in asked[1..].chunks_exact(2) {
        let hit = |kind: &str| {
            rules.chunks_exact(3).any(|r| r[0] == kind && matches(r[1], q[0]) && matches(r[2], q[1]))
        };
        println!(
            "{}",
            if hit("Deny") {
                "DENY"
            } else if hit("Allow") {
                "ALLOW"
            } else {
                "DEFAULT"
            }
        );
    }
}
