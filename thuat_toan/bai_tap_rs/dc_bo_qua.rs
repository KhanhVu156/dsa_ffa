use std::io;

fn matches(pattern: &[u8], text: &[u8]) -> bool {
    match pattern {
        [] => text.is_empty(),
        [b'*', rest @ ..] => (0..=text.len()).any(|i| matches(rest, &text[i..])),
        [p, rest @ ..] => text.first().is_some_and(|c| *p == b'?' || p == c) && matches(rest, &text[1..]),
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let n: usize = lines.next().unwrap().parse().unwrap();
    let patterns: Vec<&str> = lines.by_ref().take(n).collect();
    let sent: Vec<&str> = lines
        .skip(1)
        .filter(|file| {
            // The last pattern that matches decides.
            let last =
                patterns.iter().rfind(|p| matches(p.trim_start_matches('!').as_bytes(), file.as_bytes()));
            last.is_none_or(|p| p.starts_with('!'))
        })
        .collect();
    println!("{}", if sent.is_empty() { "KHONG CO".into() } else { sent.join("\n") });
}
