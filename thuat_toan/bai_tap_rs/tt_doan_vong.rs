use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let a = &v[1..];
    let (mut high, mut low, mut best, mut worst) = (a[0], a[0], a[0], a[0]);
    for &x in &a[1..] {
        high = x.max(high + x);
        low = x.min(low + x);
        best = best.max(high);
        worst = worst.min(low);
    }
    // Around the end = everything without the worst middle part.
    println!("{}", if best < 0 { best } else { best.max(a.iter().sum::<i64>() - worst) });
}
