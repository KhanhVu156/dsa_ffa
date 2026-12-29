use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (mut s, mut t, mut b) = (v[0], v[1], Vec::new());
    while s > 0 {
        b.push(t / s);
        (s, t) = (t % s, s);
    }
    println!("{}", join(&b));
}
