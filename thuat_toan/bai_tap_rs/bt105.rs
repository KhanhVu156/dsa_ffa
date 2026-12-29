use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let m = v[1] as usize;
    let rows: Vec<&[i64]> = v[2..].chunks(m).collect();
    let down: Vec<i64> = (0..m).map(|j| rows.iter().map(|r| r[j]).sum()).collect();
    let total: i64 = down.iter().sum();
    for r in rows {
        let across: i64 = r.iter().sum();
        let line: Vec<i64> = r.iter().zip(&down).map(|(x, d)| total - across - d + x).collect();
        println!("{}", join(&line));
    }
}
