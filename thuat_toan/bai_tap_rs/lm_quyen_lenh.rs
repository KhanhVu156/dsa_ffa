use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let lines: Vec<&str> = text.lines().collect();
    let level = ["allow", "ask", "deny"];
    let n: usize = lines[0].parse().unwrap();
    let rules: Vec<(usize, Vec<&str>)> = lines[1..=n]
        .iter()
        .map(|l| {
            let (kind, prefix) = l.split_once(' ').unwrap();
            (level.iter().position(|x| *x == kind).unwrap(), prefix.split_whitespace().collect())
        })
        .collect();
    let judge =
        |words: &[&str]| rules.iter().filter(|r| words.starts_with(&r.1)).map(|r| r.0).max().unwrap_or(1);
    for line in &lines[n + 2..] {
        let words: Vec<&str> = line.split_whitespace().collect();
        let (mut worst, mut cause) = (0, String::new());
        for part in words.split(|w| ["&&", ";", "|"].contains(w)) {
            let now = judge(part);
            if now > worst {
                (worst, cause) = (now, format!(" {}", part.join(" ")));
            }
        }
        println!("{}{cause}", level[worst]);
    }
}
