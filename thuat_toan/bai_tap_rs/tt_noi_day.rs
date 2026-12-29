use std::cmp::Reverse;
use std::collections::BinaryHeap;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut heap: BinaryHeap<_> = v[1..].iter().map(|x| Reverse(*x)).collect();
    let mut cost = 0;
    while let (Some(Reverse(a)), Some(Reverse(b))) = (heap.pop(), heap.pop()) {
        cost += a + b;
        heap.push(Reverse(a + b));
    }
    println!("{cost}");
}
