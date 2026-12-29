use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let m = v[1] as usize;
    let rows: Vec<&[i64]> = v[2..].chunks(m).collect();
    for j in 0..m {
        let line: Vec<i64> = rows.iter().rev().map(|r| r[j]).collect();
        println!("{}", join(&line));
    }
}
