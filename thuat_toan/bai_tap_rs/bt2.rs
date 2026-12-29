use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<f64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    println!("{:.4}", (v[2] - v[0]).hypot(v[3] - v[1]));
}
