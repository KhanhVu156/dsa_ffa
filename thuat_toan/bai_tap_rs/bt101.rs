use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let n = v[0] as usize;
    let rows: Vec<&[i64]> = v[1..].chunks(n).collect();
    let across: Vec<i64> = rows.iter().map(|r| r.iter().sum()).collect();
    let down: Vec<i64> = (0..n).map(|j| rows.iter().map(|r| r[j]).sum()).collect();
    let diagonals = [(0..n).map(|i| rows[i][i]).sum(), (0..n).map(|i| rows[i][n - 1 - i]).sum()];
    println!("{}\n{}", join(&across), join(&down));
    let magic = across.iter().chain(&down).chain(&diagonals).all(|x| *x == across[0]);
    println!("{}", if magic { "YES" } else { "NO" });
}
