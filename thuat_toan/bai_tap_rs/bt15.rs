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
    println!("{}", (1..v[1]).map(|m| days_in(m, v[2])).sum::<i64>() + v[0]);
}
