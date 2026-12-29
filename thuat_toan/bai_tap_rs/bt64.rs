use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (x, a) = v[1..].split_last().unwrap();
    println!("{}", a.iter().filter(|y| **y > 0 && y.count_ones() == 1).count());
    let rest: Vec<&i64> = a.iter().filter(|y| *y != x).collect();
    println!("{}", if rest.is_empty() { "RONG".into() } else { join(&rest) });
}
