use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

type Matrix = Vec<Vec<i128>>;
fn multiply(a: &Matrix, b: &Matrix) -> Matrix {
    let n = a.len();
    a.iter().map(|row| (0..n).map(|j| (0..n).map(|k| row[k] * b[k][j]).sum()).collect()).collect()
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i128> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let a: Matrix = v[2..].chunks(v[0] as usize).map(|r| r.to_vec()).collect();
    let power = (1..v[1]).fold(a.clone(), |p, _| multiply(&p, &a));
    for row in power {
        println!("{}", join(&row));
    }
}
