use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().skip(1).map(|x| x.parse().unwrap()).collect();
    let squares: i64 = v.iter().filter(|x| *x % 2 != 0).map(|x| x * x).sum();
    let negative = v.iter().filter(|x| **x < 0).count();
    let gap = v.windows(2).map(|w| w[0].abs_diff(w[1])).max().unwrap_or(0);
    println!("{squares} {negative} {gap}");
}
