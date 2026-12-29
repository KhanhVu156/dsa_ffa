use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (mut even, odd): (Vec<i64>, Vec<i64>) = v.iter().partition(|x| *x % 2 == 0);
    even.extend(odd);
    println!("{}", join(&even));
}
