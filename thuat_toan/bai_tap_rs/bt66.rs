use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut a = v[1..].to_vec();
    let (low, high) = (*a.iter().min().unwrap(), *a.iter().max().unwrap());
    println!("{high} {low}");
    let mut kept = false;
    a.retain(|x| *x != high || !std::mem::replace(&mut kept, true));
    println!("{}", join(&a));
}
