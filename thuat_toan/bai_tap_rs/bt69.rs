use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut best: &[i64] = &[];
    for run in v[1..].chunk_by(|a, b| a < b) {
        if run.len() > best.len() {
            best = run;
        }
    }
    println!("{}", join(best));
}
