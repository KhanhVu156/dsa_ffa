use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let lines: Vec<&str> = input.lines().collect();
    let numbers = |s: &str| -> Vec<i64> { s.split_whitespace().map(|x| x.parse().unwrap()).collect() };
    let (a, b, x) = (numbers(lines[0]), numbers(lines[1]), lines[2].trim().parse::<f64>().unwrap());
    let mut c = vec![0; a.len() + b.len() - 1];
    for (i, p) in a.iter().enumerate() {
        for (j, q) in b.iter().enumerate() {
            c[i + j] += p * q;
        }
    }
    println!("{}\n{:.4}", join(&c), c.iter().fold(0.0, |s, k| s * x + *k as f64));
}
