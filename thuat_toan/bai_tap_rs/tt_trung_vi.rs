use std::cmp::Reverse;
use std::collections::BinaryHeap;
use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (mut low, mut high) = (BinaryHeap::new(), BinaryHeap::new());
    let mut out = Vec::new();
    for &x in &v[1..] {
        low.push(x);
        high.push(Reverse(low.pop().unwrap()));
        if high.len() > low.len() {
            low.push(high.pop().unwrap().0);
        }
        out.push(*low.peek().unwrap());
    }
    println!("{}", join(&out));
}
