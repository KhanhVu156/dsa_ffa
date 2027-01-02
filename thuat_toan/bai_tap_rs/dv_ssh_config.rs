use std::collections::BTreeMap;
use std::io;

fn matches(p: &[u8], s: &[u8]) -> bool {
    match (p.first(), s.first()) {
        (None, rest) => rest.is_none(),
        (Some(b'*'), rest) => matches(&p[1..], s) || rest.is_some() && matches(p, &s[1..]),
        (Some(a), Some(b)) => (*a == b'?' || a == b) && matches(&p[1..], &s[1..]),
        _ => false,
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let n: usize = lines.next().unwrap().trim().parse().unwrap();
    let mut blocks: Vec<(Vec<&str>, Vec<(&str, &str)>)> = Vec::new();
    for line in lines.by_ref().take(n) {
        let mut words = line.split_whitespace();
        let key = words.next().unwrap();
        if key == "Host" {
            blocks.push((words.collect(), Vec::new()));
        } else {
            blocks.last_mut().unwrap().1.push((key, words.next().unwrap()));
        }
    }
    for host in lines.next().unwrap().split_whitespace() {
        let mut found: BTreeMap<&str, &str> = BTreeMap::new();
        for (patterns, options) in &blocks {
            let hit = |p: &str| matches(p.as_bytes(), host.as_bytes());
            let yes = patterns.iter().any(|p| !p.starts_with('!') && hit(p));
            let no = patterns.iter().filter_map(|p| p.strip_prefix('!')).any(hit);
            if yes && !no {
                for &(k, v) in options {
                    found.entry(k).or_insert(v);
                }
            }
        }
        print!("{host}");
        if found.is_empty() {
            print!(" DEFAULTS");
        }
        for (k, v) in found {
            print!(" {k}={v}");
        }
        println!();
    }
}
