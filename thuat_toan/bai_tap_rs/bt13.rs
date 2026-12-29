use std::io;

fn days_in(m: i64, y: i64) -> i64 {
    match m {
        2 if y % 4 == 0 && y % 100 != 0 || y % 400 == 0 => 29,
        2 => 28,
        4 | 6 | 9 | 11 => 30,
        _ => 31,
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (d, m, y) = (v[0], v[1], v[2]);
    if !(1..=12).contains(&m) || !(1..=days_in(m, y)).contains(&d) {
        return println!("KHONG HOP LE");
    }
    let a = (14 - m) / 12;
    let (y, m) = (y - a, m + 12 * a - 2);
    println!("{}", (d + y + y / 4 - y / 100 + y / 400 + 31 * m / 12) % 7);
}
