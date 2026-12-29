use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap};
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let s = input.trim_end();
    let mut count: HashMap<char, usize> = HashMap::new();
    for c in s.chars() {
        *count.entry(c).or_default() += 1;
    }
    let n = s.chars().count();
    let mut heap: BinaryHeap<_> = count.into_values().map(Reverse).collect();
    let mut bits = if heap.len() == 1 { n } else { 0 };
    while let (Some(Reverse(a)), Some(Reverse(b))) = (heap.pop(), heap.pop()) {
        bits += a + b;
        heap.push(Reverse(a + b));
    }
    println!("{} {bits}", 8 * n);
}
