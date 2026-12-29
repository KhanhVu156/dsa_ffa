use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (a, queries) = v[2..].split_at(v[0] as usize);
    let count = |x: &i64| a.partition_point(|y| y <= x) - a.partition_point(|y| y < x);
    println!("{}", join(&queries.iter().map(count).collect::<Vec<_>>()));
}
