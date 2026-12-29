use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let a = &v[1..];
    println!("{}", a.iter().filter(|x| *x % 4 == 0 && (*x % 10).abs() == 6).count());
    let doubled: Vec<i64> = a.iter().map(|x| if x % 2 != 0 { 2 * x } else { *x }).collect();
    println!("{}", join(&doubled));
}
