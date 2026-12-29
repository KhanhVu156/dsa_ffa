use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let words: Vec<&str> = input.split([' ', ',', '.', '\n']).filter(|w| !w.is_empty()).collect();
    let count: Vec<usize> = (1..=7).map(|k| words.iter().filter(|w| w.len() == k).count()).collect();
    println!("{}\n{}", words.len(), join(&count));
}
