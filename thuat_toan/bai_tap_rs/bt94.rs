use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let n = v[0] as usize;
    let a = &v[1..];
    let at = (0..n * n).rev().max_by_key(|&i| a[i].abs()).unwrap();
    for (i, row) in a.chunks(n).enumerate() {
        if i != at / n {
            let mut row = row.to_vec();
            row.remove(at % n);
            println!("{}", join(&row));
        }
    }
}
