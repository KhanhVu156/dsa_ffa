use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<f64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut money = v[1];
    for year in 1..=v[2] as u32 {
        money *= 1.0 + v[0];
        println!("{year} {money:.4}");
    }
}
