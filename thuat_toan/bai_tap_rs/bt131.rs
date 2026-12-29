use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let (s, c) = input.split_once('\n').unwrap();
    let c = c.trim().chars().next().unwrap();
    let letters = || s.bytes().filter(u8::is_ascii_alphabetic).map(|x| x.to_ascii_lowercase());
    let letters: Vec<u8> = letters().collect();
    println!("{}", if letters.iter().eq(letters.iter().rev()) { "YES" } else { "NO" });
    println!("{}", s.chars().filter(|x| !x.eq_ignore_ascii_case(&c)).collect::<String>());
}
