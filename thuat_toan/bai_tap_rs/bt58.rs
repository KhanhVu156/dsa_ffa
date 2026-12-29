use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let n: usize = input.trim().parse().unwrap();
    let mut prime = vec![true; n];
    for i in 2..n {
        if prime[i] {
            for j in (i * i..n).step_by(i) {
                prime[j] = false;
            }
        }
    }
    let found: Vec<usize> = (2..n).filter(|&i| prime[i]).collect();
    println!("{}", join(&found));
}
