use std::io;

fn distance(x: &str, y: &str) -> usize {
    let mut above: Vec<usize> = (0..=y.len()).collect();
    for (i, a) in x.bytes().enumerate() {
        let mut row = vec![i + 1];
        for (j, b) in y.bytes().enumerate() {
            row.push((above[j + 1] + 1).min(row[j] + 1).min(above[j] + (a != b) as usize));
        }
        above = row;
    }
    above[y.len()]
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut words = input.split_whitespace();
    let wrong = words.next().unwrap();
    let best = words.min_by_key(|w| distance(wrong, w)).unwrap();
    println!("{best} {}", distance(wrong, best));
}
