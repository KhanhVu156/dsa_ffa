use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let out: Vec<i64> = v.iter().flat_map(|&x| std::iter::once(x).chain((x % 2 == 0).then_some(0))).collect();
    println!("{}", join(&out));
}
