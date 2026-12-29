use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let n = v[0] as usize;
    let (mut a, mut b) = (&v[1..=n], &v[n + 2..]);
    let mut out = Vec::new();
    // None is smaller than any Some, so an empty list never wins.
    while let Some(x) = if a.last() >= b.last() { a.split_off_last() } else { b.split_off_last() } {
        out.push(*x);
    }
    println!("{}", join(&out));
}
