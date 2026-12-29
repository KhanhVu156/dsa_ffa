use std::cmp::Ordering;
use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (mut less, mut same, mut more) = (Vec::new(), Vec::new(), Vec::new());
    for &x in &v[2..] {
        match x.cmp(&v[1]) {
            Ordering::Less => less.push(x),
            Ordering::Equal => same.push(x),
            Ordering::Greater => more.push(x),
        }
    }
    println!("{}", join(&[less, same, more].concat()));
}
