use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut out = Vec::new();
    let mut it = v[1..].iter();
    while let Some(x) = it.next() {
        out.push(*x);
        if x % 2 != 0 {
            it.next();
        }
    }
    println!("{}", join(&out));
}
