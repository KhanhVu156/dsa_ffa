use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (n, m) = (v[0] as usize, v[1] as usize);
    let rows: Vec<&[i64]> = v[2..].chunks(m).collect();
    let lowest = |i: usize, j: usize| {
        (i.saturating_sub(1)..n.min(i + 2))
            .all(|x| (j.saturating_sub(1)..m.min(j + 2)).all(|y| (x, y) == (i, j) || rows[x][y] > rows[i][j]))
    };
    for i in 0..n {
        let line: Vec<u8> = (0..m).map(|j| lowest(i, j) as u8).collect();
        println!("{}", join(&line));
    }
}
