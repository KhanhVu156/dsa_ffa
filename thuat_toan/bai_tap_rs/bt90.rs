use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let n = v[0] as usize;
    let a = &v[1..];
    for sum in 0..2 * n - 1 {
        let line: Vec<i64> =
            (0..n).filter(|&i| i <= sum && sum - i < n).map(|i| a[i * n + sum - i]).collect();
        println!("{}", join(&line));
    }
}
