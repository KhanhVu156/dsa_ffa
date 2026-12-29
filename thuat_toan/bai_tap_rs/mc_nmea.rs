use std::io;

// Millionths of a degree, computed with integers only.
fn convert(text: &str, side: &str) -> i64 {
    let (whole, fraction) = text.split_once('.').unwrap();
    let (degrees, minutes) = whole.split_at(whole.len() - 2);
    let degrees: i64 = degrees.parse().unwrap();
    let minutes: i64 = format!("{minutes}{fraction}").parse().unwrap();
    let x = degrees * 1_000_000 + (minutes * 10 + 3) / 6;
    if matches!(side, "S" | "W") { -x } else { x }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let (body, sum) = input.trim()[1..].split_once('*').unwrap();
    if body.bytes().fold(0, |x, c| x ^ c) != u8::from_str_radix(sum, 16).unwrap() {
        return println!("BAD");
    }
    let f: Vec<&str> = body.split(',').collect();
    println!("{} {}", convert(f[1], f[2]), convert(f[3], f[4]));
}
