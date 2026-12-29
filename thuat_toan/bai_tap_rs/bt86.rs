use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let n = v[0] as usize;
    let rows: Vec<&[i64]> = v[1..].chunks(n).collect();
    let mut columns: Vec<usize> = (0..n).collect();
    columns.sort_by_key(|&j| rows.iter().map(|r| r[j]).sum::<i64>());
    for r in rows {
        let line: Vec<i64> = columns.iter().map(|&j| r[j]).collect();
        println!("{}", join(&line));
    }
}
