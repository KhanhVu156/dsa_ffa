use std::collections::HashMap;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let n: usize = lines.next().unwrap().trim().parse().unwrap();
    let mut dropped: HashMap<&str, Vec<&str>> = HashMap::new();
    for line in lines.by_ref().take(n) {
        let (name, params) = line.split_once(':').unwrap();
        dropped.insert(name, params.split_whitespace().collect());
    }
    for line in lines.skip(1) {
        let mut words = line.split_whitespace();
        let Some(list) = dropped.get(words.next().unwrap()) else {
            println!("UNKNOWN MODEL");
            continue;
        };
        let ignored: Vec<&str> =
            words.map(|p| p.split('=').next().unwrap()).filter(|p| list.contains(p)).collect();
        if ignored.is_empty() { println!("OK") } else { println!("IGNORED {}", ignored.join(" ")) }
    }
}
