use std::collections::BTreeSet;
use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn show(set: Vec<&i64>) {
    println!("{}", if set.is_empty() { "RONG".into() } else { join(&set) });
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let n = v[0] as usize;
    let a: BTreeSet<i64> = v[1..=n].iter().copied().collect();
    let b: BTreeSet<i64> = v[n + 2..].iter().copied().collect();
    show(a.intersection(&b).collect());
    show(a.union(&b).collect());
    show(a.difference(&b).collect());
}
