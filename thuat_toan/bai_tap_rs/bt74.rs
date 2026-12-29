use std::collections::HashMap;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut count = HashMap::new();
    for x in &v[1..] {
        *count.entry(x).or_insert(0) += 1;
    }
    // A HashMap has no order, so walk the input again.
    for x in &v[1..] {
        if let Some(n) = count.remove(x) {
            println!("{x} {n}");
        }
    }
}
