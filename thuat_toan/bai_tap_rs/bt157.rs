use std::io;

type Matrix = Vec<Vec<i64>>;

fn det(a: &Matrix) -> i64 {
    if a.len() == 1 {
        return a[0][0];
    }
    let minor = |j: usize| -> Matrix { a[1..].iter().map(|r| [&r[..j], &r[j + 1..]].concat()).collect() };
    (0..a.len()).map(|j| if j % 2 == 0 { 1 } else { -1 } * a[0][j] * det(&minor(j))).sum()
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    println!("{}", det(&v[1..].chunks(v[0] as usize).map(|r| r.to_vec()).collect()));
}
