use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let (s, c) = input.split_once('\n').unwrap();
    let places: Vec<usize> = s.match_indices(c.trim()).map(|(i, _)| i).collect();
    println!("{}", if places.is_empty() { "KHONG CO".into() } else { join(&places) });
}
