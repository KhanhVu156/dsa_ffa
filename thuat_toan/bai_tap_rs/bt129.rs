use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let digits: Vec<char> = input.chars().filter(|c| c.is_ascii_digit()).collect();
    let (mut out, mut from) = (String::new(), 0);
    for left in (0..4).rev() {
        // Leave enough digits for the turns to come; rev() makes max_by_key take the first of equals.
        let (i, c) =
            digits[from..digits.len() - left].iter().enumerate().rev().max_by_key(|(_, c)| **c).unwrap();
        out.push(*c);
        from += i + 1;
    }
    println!("{out}");
}
