use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let text = input.trim_end_matches('\n').to_lowercase();
    println!("{} {}", text.lines().count(), text.split_whitespace().count());
    let count: Vec<usize> = (b'a'..=b'z').map(|c| text.bytes().filter(|x| *x == c).count()).collect();
    println!("{}", join(&count));
}
