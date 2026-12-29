use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut rest = input.trim();
    while let Some(c) = rest.chars().next() {
        let word = |test: fn(char) -> bool| rest.find(|c| !test(c)).unwrap_or(rest.len());
        let (mut kind, len) = if c.is_ascii_digit() {
            ("NUM", word(|c| c.is_ascii_digit()))
        } else if c.is_ascii_alphabetic() || c == '_' {
            ("ID", word(|c| c.is_ascii_alphanumeric() || c == '_'))
        } else if ["==", "!=", "<=", ">=", "&&", "||"].iter().any(|op| rest.starts_with(op)) {
            ("OP", 2)
        } else {
            ("OP", c.len_utf8())
        };
        let (token, tail) = rest.split_at(len);
        if matches!(token, "if" | "else" | "while" | "return") {
            kind = "KW";
        }
        println!("{kind} {token}");
        rest = tail.trim_start();
    }
}
