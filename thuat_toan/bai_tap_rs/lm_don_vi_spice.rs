use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    for value in input.split_whitespace() {
        let cut = value.find(|c: char| c.is_ascii_alphabetic()).unwrap_or(value.len());
        let (number, letters) = value.split_at(cut);
        let lower = letters.to_ascii_lowercase();
        let power = match lower.as_bytes() {
            [b'm', b'e', b'g', ..] => 6,
            [b't', ..] => 12,
            [b'g', ..] => 9,
            [b'k', ..] => 3,
            [b'm', ..] => -3,
            [b'u', ..] => -6,
            [b'n', ..] => -9,
            [b'p', ..] => -12,
            [b'f', ..] => -15,
            _ => 0,
        };
        let check = if power == -3 && letters.starts_with('M') { " CHECK" } else { "" };
        println!("{number} {power}{check}");
    }
}
