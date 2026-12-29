use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut rows: Vec<Vec<&str>> = input.lines().skip(1).map(|l| l.split_whitespace().collect()).collect();
    let mut out: Vec<&str> = Vec::new();
    // Take the top row, then turn the rest a quarter to the left.
    while !rows.is_empty() {
        out.extend(rows.remove(0));
        let width = rows.first().map_or(0, Vec::len);
        rows = (0..width).rev().map(|j| rows.iter().map(|r| r[j]).collect()).collect();
    }
    println!("{}", out.join(" "));
}
