use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut a: Vec<&str> = input.split_whitespace().skip(1).collect();
    a.sort_by(|x, y| format!("{y}{x}").cmp(&format!("{x}{y}")));
    let text = a.concat();
    let number = text.trim_start_matches('0');
    println!("{}", if number.is_empty() { "0" } else { number });
}
