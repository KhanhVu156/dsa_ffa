use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let v: Vec<u64> = text.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let real = v[1] * v[2] / 100;
    let noise = v[0] * v[3] / 100000;
    let total = real + noise;
    println!("REAL {real}\nFALSE {noise}");
    println!("PRECISION {}", (real * 1000).checked_div(total).unwrap_or(0));
    println!("{}", if total <= v[4] { "USABLE" } else { "TOO NOISY" });
}
