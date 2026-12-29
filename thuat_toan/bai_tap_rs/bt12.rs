use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (a1, b1, c1, a2, b2, c2) = (v[0], v[1], v[2], v[3], v[4], v[5]);
    let (d, dx, dy) = (a1 * b2 - a2 * b1, c1 * b2 - c2 * b1, a1 * c2 - a2 * c1);
    let no_unknowns = [a1, b1, a2, b2] == [0; 4];
    if d != 0 {
        println!("{:.4} {:.4}", dx as f64 / d as f64, dy as f64 / d as f64);
    } else if dx != 0 || dy != 0 || no_unknowns && (c1 != 0 || c2 != 0) {
        println!("VO NGHIEM");
    } else {
        println!("VO SO NGHIEM");
    }
}
