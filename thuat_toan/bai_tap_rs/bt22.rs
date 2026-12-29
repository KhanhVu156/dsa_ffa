use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let n: u64 = input.trim().parse().unwrap();
    let divisors: Vec<u64> = (1..=n).filter(|i| n % i == 0).collect();
    println!("{}\n{} {}", join(&divisors), divisors.len(), divisors.iter().sum::<u64>());
}
