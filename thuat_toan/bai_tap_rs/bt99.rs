use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let n = v[0] as usize;
    let (a, b) = v[1..].split_at(n * n);
    let sum: Vec<i64> = a.iter().zip(b).map(|(x, y)| x + y).collect();
    for row in sum.chunks(n) {
        println!("{}", join(row));
    }
    for row in a.chunks(n) {
        let line: Vec<i64> = (0..n).map(|j| (0..n).map(|k| row[k] * b[k * n + j]).sum()).collect();
        println!("{}", join(&line));
    }
}
