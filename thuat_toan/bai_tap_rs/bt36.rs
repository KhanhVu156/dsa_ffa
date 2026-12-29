use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let n: usize = input.trim().parse().unwrap();
    let mut primes: Vec<u32> = Vec::new();
    for x in 2.. {
        if primes.len() == n {
            break;
        }
        if primes.iter().take_while(|p| *p * *p <= x).all(|p| x % p != 0) {
            primes.push(x);
        }
    }
    println!("{}", join(&primes));
}
