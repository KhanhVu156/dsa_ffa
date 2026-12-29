use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (n, k) = (v[0] as usize, v[1] as usize);
    let mut a = v[2..].to_vec();
    for i in 0..n {
        a.swap(k * n + i, i * n + k);
    }
    for row in a.chunks(n) {
        println!("{}", join(row));
    }
}
