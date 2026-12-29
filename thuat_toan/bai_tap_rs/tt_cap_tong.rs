use std::collections::HashMap;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut seen = HashMap::new();
    let mut pairs = 0;
    for x in &v[2..] {
        pairs += seen.get(&(v[1] - x)).unwrap_or(&0);
        *seen.entry(*x).or_insert(0) += 1;
    }
    println!("{pairs}");
}
