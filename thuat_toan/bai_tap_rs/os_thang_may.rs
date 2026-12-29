use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut asked = v[1..].to_vec();
    asked.sort_unstable();
    let (below, above) = asked.split_at(asked.partition_point(|x| *x < v[0]));
    let order: Vec<i64> = above.iter().chain(below.iter().rev()).copied().collect();
    let start = [v[0]];
    let distance: u64 = start.iter().chain(&order).zip(&order).map(|(a, b)| a.abs_diff(*b)).sum();
    println!("{}\n{distance}", join(&order));
}
