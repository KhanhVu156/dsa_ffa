use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<f64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (r, d) = (v[2], (v[3] - v[0]).hypot(v[4] - v[1]));
    println!(
        "{}",
        if (d - r).abs() < 1e-6 {
            "TREN"
        } else if d < r {
            "TRONG"
        } else {
            "NGOAI"
        }
    );
}
