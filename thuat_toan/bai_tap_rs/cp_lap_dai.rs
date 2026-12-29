use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let s = input.trim();
    let mut suffixes: Vec<&str> = (0..s.len()).map(|i| &s[i..]).collect();
    suffixes.sort_unstable();
    let mut best = "";
    for w in suffixes.windows(2) {
        let same = w[0].bytes().zip(w[1].bytes()).take_while(|(a, b)| a == b).count();
        if same > best.len() {
            best = &w[0][..same];
        }
    }
    println!("{}", if best.is_empty() { "NONE" } else { best });
}
