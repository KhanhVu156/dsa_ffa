use std::f64::consts::TAU;
use std::io;

fn power(x: &[f64], k: f64) -> f64 {
    let c = 2.0 * (TAU * k / x.len() as f64).cos();
    let (s1, s2) = x.iter().fold((0.0, 0.0), |(s1, s2), v| (v + c * s1 - s2, s1));
    s1 * s1 + s2 * s2 - c * s1 * s2
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<f64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (bins, x) = v[2..].split_at(v[1] as usize);
    // f64 has no Ord because of NaN; total_cmp gives a full order.
    let best = bins.iter().max_by(|a, b| power(x, **a).total_cmp(&power(x, **b)));
    println!("{}", best.unwrap());
}
