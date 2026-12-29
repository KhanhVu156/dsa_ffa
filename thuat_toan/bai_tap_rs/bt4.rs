use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    v.sort_unstable();
    let (a, b, c) = (v[0], v[1], v[2]);
    if a + b <= c {
        return println!("KHONG");
    }
    println!(
        "{}",
        if a == c {
            "DEU"
        } else if a == b || b == c {
            "CAN"
        } else if a * a + b * b == c * c {
            "VUONG"
        } else {
            "THUONG"
        }
    );
    let (x, y, z) = (a as f64, b as f64, c as f64);
    let p = (x + y + z) / 2.0;
    println!("{:.4}", (p * (p - x) * (p - y) * (p - z)).sqrt());
}
