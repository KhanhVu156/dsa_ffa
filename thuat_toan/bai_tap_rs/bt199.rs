use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut records: Vec<&str> = input.lines().filter(|l| !l.is_empty()).collect();
    records.sort_by_key(|r| r.split(':').nth(1).unwrap().split_whitespace().collect::<Vec<_>>());
    println!("{}", records.join("\n"));
}
