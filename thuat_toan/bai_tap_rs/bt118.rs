use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    println!("{}", input.split_whitespace().collect::<Vec<_>>().join(" "));
    let words = input.split(|c: char| !c.is_ascii_alphabetic()).filter(|w| !w.is_empty());
    let names: Vec<String> = words.map(|w| w[..1].to_uppercase() + &w[1..].to_lowercase()).collect();
    println!("{}", names.join(", "));
}
