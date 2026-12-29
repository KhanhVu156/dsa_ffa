use std::collections::BTreeMap;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut users: BTreeMap<&str, Vec<u64>> = BTreeMap::new();
    for line in input.lines().skip(1) {
        if let Some((name, ms)) = line.split_once(' ') {
            // Add ms to the list of this user.
        }
    }
    for (name, times) in &users {
        println!("{name}");
    }
}
