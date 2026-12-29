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
    let next = if d < days_in(m, y) {
        (d + 1, m, y)
    } else if m < 12 {
        (1, m + 1, y)
    } else {
        (1, 1, y + 1)
    };
    let previous = if d > 1 {
        (d - 1, m, y)
    } else if m > 1 {
        (days_in(m - 1, y), m - 1, y)
    } else {
        (31, 12, y - 1)
    };
    for (d, m, y) in [next, previous] {
        println!("{d:02}/{m:02}/{y}");
    }
}
