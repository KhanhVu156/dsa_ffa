use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    for line in input.lines().skip(1) {
        let v: Vec<u8> = line.split_whitespace().map(|x| x.parse().unwrap()).collect();
        let (a, b) = (v[0], v[1]);
        let checked = match a.checked_add(b) {
            Some(x) => x.to_string(),
            None => "none".to_string(),
        };
        println!("{} {} {}", a.wrapping_add(b), a.saturating_add(b), checked);
    }
}
