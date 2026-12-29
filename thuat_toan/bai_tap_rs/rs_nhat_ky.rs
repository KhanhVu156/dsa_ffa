use std::collections::BTreeMap;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut users: BTreeMap<&str, Vec<u64>> = BTreeMap::new();
    for line in input.lines().skip(1) {
        if let Some((name, ms)) = line.split_once(' ') {
            users.entry(name).or_default().push(ms.trim().parse().unwrap());
        }
    }
    for (name, t) in &users {
        println!("{name} {} {} {}", t.len(), t.iter().sum::<u64>(), t.iter().max().unwrap());
    }
}
