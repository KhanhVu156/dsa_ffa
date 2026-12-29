use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<f64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let d = (v[0] - v[3]).hypot(v[1] - v[4]);
    let (sum, diff) = (v[2] + v[5], (v[2] - v[5]).abs());
    let zero = |x: f64| x.abs() < 1e-6;
    let text = if zero(d) && zero(diff) {
        "TRUNG NHAU"
    } else if zero(d - sum) {
        "TIEP XUC NGOAI"
    } else if d > sum {
        "NGOAI NHAU"
    } else if zero(d - diff) {
        "TIEP XUC TRONG"
    } else if d < diff {
        "TRONG NHAU"
    } else {
        "CAT NHAU"
    };
    println!("{text}");
}
