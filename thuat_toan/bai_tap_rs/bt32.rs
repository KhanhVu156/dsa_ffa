use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut n: u64 = input.trim().parse().unwrap();
    let mut seen = vec![n];
    while n != 1 {
        n = if n.is_multiple_of(2) { n / 2 } else { 3 * n + 1 };
        seen.push(n);
    }
    println!("{}\n{}", join(&seen), seen.len());
}
