use std::collections::HashSet;
use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let odd: Vec<i64> = v[1..].iter().copied().filter(|x| *x < 0 && x % 2 != 0).collect();
    if odd.is_empty() {
        println!("KHONG CO");
    } else {
        println!("{:.4}", odd.iter().sum::<i64>() as f64 / odd.len() as f64);
    }
    let mut seen = HashSet::new();
    let first: Vec<i64> = v[1..].iter().copied().filter(|x| seen.insert(*x)).collect();
    println!("{}", join(&first));
}
