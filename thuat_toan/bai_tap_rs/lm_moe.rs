use std::cmp::Reverse;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (n, e, k, capacity) = (v[0], v[1] as usize, v[2] as usize, v[3]);
    let mut wanted = vec![0; e];
    for s in v[4..].chunks(e) {
        let mut order: Vec<usize> = (0..e).collect();
        order.sort_by_key(|&i| Reverse(s[i]));
        for &x in &order[..k] {
            wanted[x] += 1;
        }
    }
    let taken: Vec<i64> = wanted.iter().map(|&w| capacity.min(w)).collect();
    println!("{}", taken.iter().map(i64::to_string).collect::<Vec<_>>().join(" "));
    println!("{}", n * k as i64 - taken.iter().sum::<i64>());
    println!("{:.2}", (wanted.iter().max().unwrap() * e as i64) as f64 / (n * k as i64) as f64);
}
