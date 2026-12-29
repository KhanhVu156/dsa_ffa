use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let n = v[0] as usize;
    let rows: Vec<&[i64]> = v[1..].chunks(n).collect();
    let bishop = |i: usize, j: usize| -> i64 {
        let line = |x: usize| (0..n).filter(move |&y| x.abs_diff(i) == y.abs_diff(j)).map(move |y| (x, y));
        (0..n).flat_map(line).map(|(x, y)| rows[x][y]).sum()
    };
    for i in 0..n {
        let line: Vec<i64> = (0..n).map(|j| bishop(i, j)).collect();
        println!("{}", join(&line));
    }
}
