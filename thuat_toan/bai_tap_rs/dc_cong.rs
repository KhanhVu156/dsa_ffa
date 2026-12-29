use std::collections::HashSet;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut used = HashSet::new();
    for line in input.lines().skip(1) {
        let (name, ports) = line.split_once(' ').unwrap();
        let outside = ports.trim().split(':').next();
        println!("{name} {}", if used.insert(outside) { "OK" } else { "LOI" });
    }
}
