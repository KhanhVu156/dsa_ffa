use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (n, k, m) = (v[0], v[1] as usize, v[2]);
    let mut row = vec![0; k + 1];
    row[0] = 1;
    // Right to left, so row[j - 1] still belongs to the row above.
    for _ in 0..n {
        for j in (1..=k).rev() {
            row[j] = (row[j] + row[j - 1]) % m;
        }
    }
    println!("{}", row[k] % m);
}
