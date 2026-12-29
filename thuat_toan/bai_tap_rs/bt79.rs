use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (x, a) = v[1..].split_last().unwrap();
    println!("{}", a.iter().min_by_key(|y| y.abs_diff(*x)).unwrap());
    let mut out = Vec::new();
    for y in a {
        out.push(*y);
        if *y < 0 {
            out.push(1);
        }
    }
    println!("{}", join(&out));
}
