use std::io;

// Derived ordering: Number sorts before Text, and a shorter list before a longer one.
#[derive(PartialEq, Eq, PartialOrd, Ord)]
enum Part {
    Number(u64),
    Text(String),
}

fn key(version: &str) -> (Vec<u64>, bool, Vec<Part>) {
    let (main, pre) = version.split_once('-').unwrap_or((version, ""));
    let part = |p: &str| p.parse().map_or_else(|_| Part::Text(p.into()), Part::Number);
    let parts = pre.split('.').filter(|p| !p.is_empty()).map(part).collect();
    (main.split('.').map(|x| x.parse().unwrap()).collect(), pre.is_empty(), parts)
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut versions: Vec<&str> = input.split_whitespace().skip(1).collect();
    versions.sort_by_cached_key(|v| key(v));
    println!("{}", versions.join("\n"));
}
