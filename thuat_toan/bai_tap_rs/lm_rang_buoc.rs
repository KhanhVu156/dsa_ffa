use std::cmp::Reverse;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let labels: Vec<&str> = lines.next().unwrap().split_whitespace().collect();
    let steps: usize = lines.next().unwrap().trim().parse().unwrap();
    let mut text = String::new();
    for line in lines.take(steps) {
        let total = line.split_whitespace().count();
        let valid: Vec<(Reverse<u32>, &str)> = line
            .split_whitespace()
            .map(|x| x.rsplit_once(':').unwrap())
            .filter(|(t, _)| {
                labels.iter().any(|l| l.strip_prefix(text.as_str()).is_some_and(|r| r.starts_with(t)))
            })
            .map(|(t, s)| (Reverse(s.parse().unwrap()), t))
            .collect();
        match valid.iter().min() {
            Some((_, t)) => {
                println!("{t} {}", total - valid.len());
                text += t;
            }
            None if labels.contains(&text.as_str()) => return println!("END {total}"),
            None => return println!("STUCK"),
        }
    }
    println!("CUT");
}
