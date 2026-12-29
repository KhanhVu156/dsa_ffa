use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn row(k: usize) -> Vec<u64> {
    if k == 0 {
        return vec![1];
    }
    let above = row(k - 1);
    let mut out = vec![1];
    out.extend(above.windows(2).map(|w| w[0] + w[1]));
    out.push(1);
    out
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let n: usize = input.trim().parse().unwrap();
    for k in 0..=n {
        println!("{}", join(&row(k)));
    }
}
